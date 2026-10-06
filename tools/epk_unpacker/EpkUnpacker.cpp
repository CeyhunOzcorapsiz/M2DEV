#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <filesystem>
#include <cstdint>
#include <cstring>
#include <algorithm>

#include <lzo/lzo1x.h>

namespace fs = std::filesystem;

constexpr uint32_t MARK_VALID_ETER_PACK       = 0x5A4F434D; // MCOZ
constexpr uint32_t MARK_VALID_ETER_INDEX      = 0x5A4F434D; // MCOZ
constexpr uint32_t MARK_DECRYPTION_SUCCESS    = 0x5A4F434D; // MCOZ
constexpr uint32_t MARK_DECOMPRESSION_SUCCESS = 0x444b5045; // EPKD

const uint32_t g_default_index_key[4] = {0x02B09EB9, 0x0581696F, 0x289B9863, 0x001A1879};
const uint32_t g_default_pack_key[4]  = {0x04B4B822, 0x1F6EB264, 0x0018EAAE, 0x1CFBF6A6};

#pragma pack(push, 1)
struct EterIndexHeader
{
    uint32_t Mark;
    uint32_t DecryptedSize;
    uint32_t CompressedSize;
    uint32_t DecompressedSize;
};

struct EterIndexInfo
{
    uint32_t Mark;
    uint32_t Version;
    uint32_t FileCount;
};

struct EterIndexItem
{
    uint32_t Index;
    char     VirtualPath[160];
    uint32_t UnkZeroDword;
    uint32_t VirtualPathCRC32;
    uint32_t Size;
    uint32_t StoredSize;
    uint32_t CRC32;
    uint32_t Offset;
    uint8_t  StorageType;
    uint8_t  _PADDING[3];
};

struct EterPackHeader
{
    uint32_t Mark;
    uint32_t EncryptedSize;
    uint32_t CompressedSize;
    uint32_t DecompressedSize;
};
#pragma pack(pop)

void XTEA_DECRYPT(uint32_t* v, const uint32_t* k)
{
    uint32_t sum = 0xC6EF3720, delta = 0x61C88647;
    uint32_t v0 = v[0], v1 = v[1];

    for (int i = 0; i < 32; i++)
    {
        v1 -= (v0 + (16 * v0 ^ (v0 >> 5))) ^ (sum + k[(sum >> 11) & 3]);
        sum += delta;
        v0 -= (v1 + (16 * v1 ^ (v1 >> 5))) ^ (sum + k[sum & 3]);
    }

    v[0] = v0; v[1] = v1;
}

void EterPackDecrypt(uint32_t* aRawData, const uint32_t* vKey, size_t iSize)
{
    if (!aRawData || !vKey || iSize == 0) return;
    if (iSize % 8) iSize = iSize - (iSize % 8);

    for (size_t i = 0; i < iSize / 8; i++)
        XTEA_DECRYPT(&aRawData[i * 2], vKey);
}

std::vector<uint8_t> ReadEntireFile(const fs::path& p)
{
    std::ifstream f(p, std::ios::binary | std::ios::ate);
    if (!f.is_open()) return {};
    auto size = f.tellg();
    f.seekg(0, std::ios::beg);
    std::vector<uint8_t> buf(size);
    if (!f.read(reinterpret_cast<char*>(buf.data()), size)) return {};
    return buf;
}

bool Unpack(const fs::path& eixPath, const fs::path& epkPath, const fs::path& outDir)
{
    auto eixData = ReadEntireFile(eixPath);
    if (eixData.size() < sizeof(EterIndexHeader)) {
        std::cerr << "[-] Error reading EIX file or file too small: " << eixPath << std::endl;
        return false;
    }

    auto epkData = ReadEntireFile(epkPath);
    if (epkData.empty()) {
        std::cerr << "[-] Error reading EPK file: " << epkPath << std::endl;
        return false;
    }

    const auto* header = reinterpret_cast<const EterIndexHeader*>(eixData.data());
    if (header->Mark != MARK_VALID_ETER_INDEX) {
        std::cerr << "[-] Invalid EIX mark: 0x" << std::hex << header->Mark << std::dec << std::endl;
        return false;
    }

    size_t encryptedPartSize = eixData.size() - sizeof(EterIndexHeader);
    std::vector<uint8_t> decryptedData(eixData.begin() + sizeof(EterIndexHeader), eixData.end());

    EterPackDecrypt(reinterpret_cast<uint32_t*>(decryptedData.data()), g_default_index_key, encryptedPartSize);

    if (decryptedData.size() < 4 || *reinterpret_cast<const uint32_t*>(decryptedData.data()) != MARK_DECRYPTION_SUCCESS) {
        std::cerr << "[-] EIX Decryption failed (bad key or corrupt file)" << std::endl;
        return false;
    }

    std::vector<uint8_t> decompressedEix(header->DecompressedSize);
    lzo_uint outLen = 0;
    int res = lzo1x_decompress(
        decryptedData.data() + sizeof(uint32_t),
        header->CompressedSize,
        decompressedEix.data(),
        &outLen,
        nullptr
    );

    if (res != LZO_E_OK || outLen != header->DecompressedSize) {
        std::cerr << "[-] EIX Decompression failed (code: " << res << ", got " << outLen << ", expected " << header->DecompressedSize << ")" << std::endl;
        return false;
    }

    const auto* info = reinterpret_cast<const EterIndexInfo*>(decompressedEix.data());
    if (info->Mark != MARK_DECOMPRESSION_SUCCESS) {
        std::cerr << "[-] Invalid index info mark: 0x" << std::hex << info->Mark << std::dec << std::endl;
        return false;
    }

    const auto* items = reinterpret_cast<const EterIndexItem*>(decompressedEix.data() + sizeof(EterIndexInfo));
    std::cout << "[+] Found " << info->FileCount << " files in " << eixPath.filename().string() << std::endl;

    fs::create_directories(outDir);

    int successCount = 0;
    int errorCount = 0;

    for (uint32_t i = 0; i < info->FileCount; ++i) {
        const auto& item = items[i];
        std::string rawPath(item.VirtualPath);
        
        // Clean up path separators
        std::string cleanPath;
        for (char c : rawPath) {
            if (c == '\\') cleanPath += '/';
            else cleanPath += c;
        }

        // Remove drive letters like "d:/" if present
        if (cleanPath.rfind("d:/", 0) == 0 || cleanPath.rfind("D:/", 0) == 0) {
            cleanPath = cleanPath.substr(3);
        }

        fs::path destPath = outDir / cleanPath;
        fs::create_directories(destPath.parent_path());

        if (item.Offset + item.StoredSize > epkData.size()) {
            std::cerr << "[-] Item offset out of bounds: " << cleanPath << std::endl;
            errorCount++;
            continue;
        }

        std::vector<uint8_t> fileBytes;

        if (item.StorageType == 0) { // NO_COMPRESSION_NO_ENCODING
            fileBytes.assign(epkData.begin() + item.Offset, epkData.begin() + item.Offset + item.StoredSize);
        }
        else if (item.StorageType == 1) { // LZO_COMPRESSION_NO_ENCODING
            if (item.StoredSize < sizeof(EterPackHeader) + sizeof(uint32_t)) {
                errorCount++;
                continue;
            }
            const auto* packHdr = reinterpret_cast<const EterPackHeader*>(epkData.data() + item.Offset);
            fileBytes.resize(packHdr->DecompressedSize);
            lzo_uint decLen = 0;
            int r = lzo1x_decompress(
                epkData.data() + item.Offset + sizeof(EterPackHeader) + sizeof(uint32_t),
                packHdr->CompressedSize,
                fileBytes.data(),
                &decLen,
                nullptr
            );
            if (r != LZO_E_OK) {
                std::cerr << "[-] Error decompressing type 1 file: " << cleanPath << std::endl;
                errorCount++;
                continue;
            }
        }
        else if (item.StorageType == 2) { // LZO_COMPRESSION_XTEA_ENCODING
            if (item.StoredSize < sizeof(EterPackHeader)) {
                errorCount++;
                continue;
            }
            const auto* packHdr = reinterpret_cast<const EterPackHeader*>(epkData.data() + item.Offset);
            std::vector<uint8_t> decBuf(packHdr->EncryptedSize);
            std::memcpy(decBuf.data(), epkData.data() + item.Offset + sizeof(EterPackHeader), packHdr->EncryptedSize);
            EterPackDecrypt(reinterpret_cast<uint32_t*>(decBuf.data()), g_default_pack_key, packHdr->EncryptedSize);

            fileBytes.resize(packHdr->DecompressedSize);
            lzo_uint decLen = 0;
            int r = lzo1x_decompress(
                decBuf.data() + sizeof(uint32_t),
                packHdr->CompressedSize,
                fileBytes.data(),
                &decLen,
                nullptr
            );
            if (r != LZO_E_OK) {
                std::cerr << "[-] Error decompressing type 2 file: " << cleanPath << std::endl;
                errorCount++;
                continue;
            }
        }
        else {
            std::cerr << "[-] Unsupported storage type " << (int)item.StorageType << " for: " << cleanPath << std::endl;
            errorCount++;
            continue;
        }

        std::ofstream out(destPath, std::ios::binary);
        if (out.is_open()) {
            out.write(reinterpret_cast<const char*>(fileBytes.data()), fileBytes.size());
            successCount++;
        } else {
            errorCount++;
        }
    }

    std::cout << "[+] Unpacked " << successCount << " files (" << errorCount << " errors) to " << outDir << std::endl;
    return true;
}

int main(int argc, char* argv[])
{
    if (lzo_init() != LZO_E_OK) {
        std::cerr << "[-] Failed to initialize LZO library" << std::endl;
        return 1;
    }

    if (argc < 3) {
        std::cout << "Usage: EpkUnpacker <archive_name_without_extension_or_full_path> <output_dir>" << std::endl;
        std::cout << "Example: EpkUnpacker c:\\Metin2\\pack\\cw_weapon c:\\Extracted\\cw_weapon" << std::endl;
        return 1;
    }

    fs::path base = argv[1];
    fs::path outDir = argv[2];

    fs::path eixPath = base;
    fs::path epkPath = base;

    if (eixPath.extension() == ".eix" || eixPath.extension() == ".epk") {
        eixPath.replace_extension(".eix");
        epkPath.replace_extension(".epk");
    } else {
        eixPath += ".eix";
        epkPath += ".epk";
    }

    if (!fs::exists(eixPath)) {
        std::cerr << "[-] EIX file not found: " << eixPath << std::endl;
        return 1;
    }
    if (!fs::exists(epkPath)) {
        std::cerr << "[-] EPK file not found: " << epkPath << std::endl;
        return 1;
    }

    return Unpack(eixPath, epkPath, outDir) ? 0 : 1;
}
