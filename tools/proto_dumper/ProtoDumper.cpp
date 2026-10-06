#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <cstdint>
#include <cstring>
#include <lzo/lzo1x.h>

typedef uint8_t BYTE;
typedef uint16_t WORD;
typedef uint32_t DWORD;

#pragma pack(push, 1)
struct TItemLimit
{
    BYTE bType;
    int32_t lValue;
};

struct TItemApply
{
    BYTE bType;
    int32_t lValue;
};

struct TClientItemTable
{
    DWORD       dwVnum;
    DWORD       dwVnumRange;
    char        szName[64 + 1];
    char        szLocaleName[64 + 1];
    BYTE        bType;
    BYTE        bSubType;
    BYTE        bWeight;
    BYTE        bSize;
    DWORD       dwAntiFlags;
    DWORD       dwFlags;
    DWORD       dwWearFlags;
    DWORD       dwImmuneFlag;
    DWORD       dwGold;
    DWORD       dwShopBuyPrice;
    TItemLimit  aLimits[2];
    TItemApply  aApplies[3];
    int32_t     alValues[6];
    int32_t     alSockets[3];
    DWORD       dwRefinedVnum;
    WORD        wRefineSet;
    BYTE        bAlterToMagicItemPct;
    BYTE        bSpecular;
    BYTE        bGainSocketPct;
};
#pragma pack(pop)

#pragma pack(push, 4)
struct LZHeader {
    DWORD dwFourCC;
    DWORD dwEncryptSize;
    DWORD dwCompressedSize;
    DWORD dwRealSize;
};
#pragma pack(pop)

const DWORD g_adwItemProtoKey[4] = { 173217, 72619434, 408587239, 27973291 };

void TEA_Decrypt(DWORD* dest, const DWORD* src, const DWORD* key, size_t size)
{
    size_t numBlocks = size / 8;
    for (size_t i = 0; i < numBlocks; i++) {
        DWORD y = src[i * 2], z = src[i * 2 + 1];
        DWORD sum = 0xC6EF3720, delta = 0x9E3779B9;
        for (int r = 0; r < 32; r++) {
            z -= ((y << 4) + key[2]) ^ (y + sum) ^ ((y >> 5) + key[3]);
            y -= ((z << 4) + key[0]) ^ (z + sum) ^ ((z >> 5) + key[1]);
            sum -= delta;
        }
        dest[i * 2] = y;
        dest[i * 2 + 1] = z;
    }
}

void TEA_Encrypt(DWORD* dest, const DWORD* src, const DWORD* key, size_t size)
{
    size_t numBlocks = size / 8;
    for (size_t i = 0; i < numBlocks; i++) {
        DWORD y = src[i * 2], z = src[i * 2 + 1];
        DWORD sum = 0, delta = 0x9E3779B9;
        for (int r = 0; r < 32; r++) {
            sum += delta;
            y += ((z << 4) + key[0]) ^ (z + sum) ^ ((z >> 5) + key[1]);
            z += ((y << 4) + key[2]) ^ (y + sum) ^ ((y >> 5) + key[3]);
        }
        dest[i * 2] = y;
        dest[i * 2 + 1] = z;
    }
}

void XTEA_Decrypt(DWORD* dest, const DWORD* src, const DWORD* key, size_t size)
{
    size_t numBlocks = size / 8;
    for (size_t i = 0; i < numBlocks; i++) {
        DWORD v0 = src[i * 2], v1 = src[i * 2 + 1];
        DWORD sum = 0xC6EF3720, delta = 0x61C88647;
        for (int r = 0; r < 32; r++) {
            v1 -= (v0 + (16 * v0 ^ (v0 >> 5))) ^ (sum + key[(sum >> 11) & 3]);
            sum += delta;
            v0 -= (v1 + (16 * v1 ^ (v1 >> 5))) ^ (sum + key[sum & 3]);
        }
        dest[i * 2] = v0;
        dest[i * 2 + 1] = v1;
    }
}

int main(int argc, char* argv[])
{
    if (argc < 3) {
        std::cout << "Usage: ProtoDumper <item_proto_path> <output_txt_path>" << std::endl;
        return 1;
    }

    std::ifstream file(argv[1], std::ios::binary);
    if (!file.is_open()) {
        std::cerr << "Cannot open file " << argv[1] << std::endl;
        return 1;
    }

    DWORD fourcc = 0, version = 0, stride = 0, elements = 0, dataSize = 0;
    file.read(reinterpret_cast<char*>(&fourcc), 4);
    file.read(reinterpret_cast<char*>(&version), 4);
    file.read(reinterpret_cast<char*>(&stride), 4);
    file.read(reinterpret_cast<char*>(&elements), 4);
    file.read(reinterpret_cast<char*>(&dataSize), 4);

    std::cout << "[+] FourCC: 0x" << std::hex << fourcc << std::dec << " Ver: " << version 
              << " Stride: " << stride << " Elements: " << elements << " DataSize: " << dataSize << std::endl;

    std::vector<BYTE> encBuf(dataSize);
    file.read(reinterpret_cast<char*>(encBuf.data()), dataSize);

    const auto* lzHdr = reinterpret_cast<const LZHeader*>(encBuf.data());
    std::cout << "[+] LZ FourCC: 0x" << std::hex << lzHdr->dwFourCC << std::dec 
              << " EncSize: " << lzHdr->dwEncryptSize << " CompSize: " << lzHdr->dwCompressedSize 
              << " RealSize: " << lzHdr->dwRealSize << std::endl;

    const BYTE* encData = encBuf.data() + sizeof(LZHeader);
    std::vector<BYTE> decBuf(lzHdr->dwEncryptSize);

    // Try TEA_Decrypt
    TEA_Decrypt(reinterpret_cast<DWORD*>(decBuf.data()), reinterpret_cast<const DWORD*>(encData), g_adwItemProtoKey, lzHdr->dwEncryptSize);
    DWORD testMark = *reinterpret_cast<const DWORD*>(decBuf.data());
    std::cout << "[*] TEA_Decrypt first dword: 0x" << std::hex << testMark << std::dec << std::endl;

    if (testMark != 0x5a4f434d) {
        TEA_Encrypt(reinterpret_cast<DWORD*>(decBuf.data()), reinterpret_cast<const DWORD*>(encData), g_adwItemProtoKey, lzHdr->dwEncryptSize);
        testMark = *reinterpret_cast<const DWORD*>(decBuf.data());
        std::cout << "[*] TEA_Encrypt first dword: 0x" << std::hex << testMark << std::dec << std::endl;
    }

    if (testMark != 0x5a4f434d) {
        XTEA_Decrypt(reinterpret_cast<DWORD*>(decBuf.data()), reinterpret_cast<const DWORD*>(encData), g_adwItemProtoKey, lzHdr->dwEncryptSize);
        testMark = *reinterpret_cast<const DWORD*>(decBuf.data());
        std::cout << "[*] XTEA_Decrypt first dword: 0x" << std::hex << testMark << std::dec << std::endl;
    }

    if (testMark != 0x5a4f434d) {
        std::cerr << "[-] None of the standard ciphers matched 0x5a4f434d!" << std::endl;
        return 1;
    }

    std::vector<BYTE> realBuf(lzHdr->dwRealSize);
    lzo_uint outLen = lzHdr->dwRealSize;
    if (lzo_init() != LZO_E_OK) {
        std::cerr << "[-] LZO Init failed" << std::endl;
        return 1;
    }

    int r = lzo1x_decompress(decBuf.data() + 4, lzHdr->dwCompressedSize, realBuf.data(), &outLen, nullptr);
    if (r != LZO_E_OK || outLen != lzHdr->dwRealSize) {
        std::cerr << "[-] Decompress failed: " << r << ", got " << outLen << ", expected " << lzHdr->dwRealSize << std::endl;
        return 1;
    }

    std::cout << "[+] Successfully decompressed " << outLen << " bytes!" << std::endl;

    std::ofstream rawOut("c:\\Users\\Ceyhun\\Desktop\\M2DEV\\Celestial_extracted\\item_proto_decompressed.bin", std::ios::binary);
    rawOut.write((const char*)realBuf.data(), realBuf.size());
    rawOut.close();

    std::ofstream out(argv[2]);
    if (!out.is_open()) {
        std::cerr << "Cannot open output file" << std::endl;
        return 1;
    }

    out << "Vnum\tName\tLocaleName\tType\tSubType\tSize\tAntiFlags\tFlags\tWearFlags\tImmuneFlags\tGold\tShopBuyPrice\tLimitType0\tLimitVal0\tLimitType1\tLimitVal1\tApplyType0\tApplyVal0\tApplyType1\tApplyVal1\tApplyType2\tApplyVal2\tVal0\tVal1\tVal2\tVal3\tVal4\tVal5\tSocket0\tSocket1\tSocket2\tRefinedVnum\tRefineSet\n";

    size_t actualStride = stride > 0 ? stride : sizeof(TClientItemTable);
    size_t count = lzHdr->dwRealSize / actualStride;
    std::cout << "[+] Dumping " << count << " items..." << std::endl;

    for (size_t i = 0; i < count; ++i) {
        const auto* item = reinterpret_cast<const TClientItemTable*>(realBuf.data() + i * actualStride);
        out << item->dwVnum << "\t" << item->szName << "\t" << item->szLocaleName << "\t" 
            << (int)item->bType << "\t" << (int)item->bSubType << "\t" << (int)item->bSize << "\t"
            << item->dwAntiFlags << "\t" << item->dwFlags << "\t" << item->dwWearFlags << "\t" << item->dwImmuneFlag << "\t"
            << item->dwGold << "\t" << item->dwShopBuyPrice << "\t"
            << (int)item->aLimits[0].bType << "\t" << item->aLimits[0].lValue << "\t"
            << (int)item->aLimits[1].bType << "\t" << item->aLimits[1].lValue << "\t"
            << (int)item->aApplies[0].bType << "\t" << item->aApplies[0].lValue << "\t"
            << (int)item->aApplies[1].bType << "\t" << item->aApplies[1].lValue << "\t"
            << (int)item->aApplies[2].bType << "\t" << item->aApplies[2].lValue << "\t"
            << item->alValues[0] << "\t" << item->alValues[1] << "\t" << item->alValues[2] << "\t"
            << item->alValues[3] << "\t" << item->alValues[4] << "\t" << item->alValues[5] << "\t"
            << item->alSockets[0] << "\t" << item->alSockets[1] << "\t" << item->alSockets[2] << "\t"
            << item->dwRefinedVnum << "\t" << item->wRefineSet << "\n";
    }

    std::cout << "[+] Finished dumping " << count << " items to " << argv[2] << "!" << std::endl;
    return 0;
}
