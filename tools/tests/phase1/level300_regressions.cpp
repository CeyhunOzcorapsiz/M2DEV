#include "../../../m2dev-server-src/src/common/level_rules.h"
#include "../../../m2dev-client-src/src/GameLib/MobProtoFormat.h"

#include <cstdlib>
#include <iostream>
#include <vector>

void Check(bool condition, const char* message)
{
    if (!condition)
    {
        std::cerr << message << '\n';
        std::exit(1);
    }
}

template <typename Row>
void CheckRoundTrip(unsigned level, std::uint32_t magic)
{
    Row original{};
    original.dwVnum = 123456;
    original.bLevel = static_cast<decltype(original.bLevel)>(level);
    original.bSize = 3;
    original.dwExp = 1500000000;
    original.dwMaxHP = 2000000000;
    original.dwMonsterColor = 0xaabbccdd;
    original.Skills[4] = {789, 40};
    original.bRevivePoint = 77;
    std::memcpy(original.szName, "test mob", 9);
    mob_proto::MobTable decoded{};
    Check(mob_proto::DecodeRecord(&original, sizeof(original), magic, decoded), "decode failed");
    Check(decoded.dwVnum == original.dwVnum && decoded.bLevel == level && decoded.bSize == 3,
        "level or adjacent field corrupted");
    Check(decoded.dwExp == 1500000000 && decoded.dwMaxHP == 2000000000 &&
        decoded.dwMonsterColor == 0xaabbccdd && decoded.Skills[4].dwVnum == 789 &&
        decoded.Skills[4].bLevel == 40 && decoded.bRevivePoint == 77 &&
        std::strcmp(decoded.szName, "test mob") == 0, "legacy conversion lost trailing fields");
}

void CheckHeaders()
{
    for (const auto magic : {mob_proto::LegacyMagic, mob_proto::Magic})
    {
        // Minimal encrypted fixture: header + LZO header + one encrypted block + padding.
        mob_proto::Header header{magic, 1, 28};
        mob_proto::LzoHeader lzo{mob_proto::LzoMagic, 8, 4,
            static_cast<std::uint32_t>(mob_proto::RecordSize(magic))};
        std::vector<std::uint8_t> file(sizeof(header) + header.dataSize);
        std::memcpy(file.data(), &header, sizeof(header));
        std::memcpy(file.data() + sizeof(header), &lzo, sizeof(lzo));
        mob_proto::Header out{};
        Check(mob_proto::ValidateFile(file.data(), file.size(), out), "valid header rejected");
        for (std::size_t size = 0; size < file.size(); ++size)
            Check(!mob_proto::ValidateFile(file.data(), size, out), "truncated file accepted");
        header.count = 2;
        std::memcpy(file.data(), &header, sizeof(header));
        Check(!mob_proto::ValidateFile(file.data(), file.size(), out), "count mismatch accepted");
        header.count = 1;
        std::memcpy(file.data(), &header, sizeof(header));
        lzo.encryptSize = 32;
        std::memcpy(file.data() + sizeof(header), &lzo, sizeof(lzo));
        Check(!mob_proto::ValidateFile(file.data(), file.size(), out), "oversized encrypted input accepted");
        lzo.encryptSize = 7;
        std::memcpy(file.data() + sizeof(header), &lzo, sizeof(lzo));
        Check(!mob_proto::ValidateFile(file.data(), file.size(), out), "unaligned TEA input accepted");
        lzo.encryptSize = 0;
        lzo.compressedSize = 4;
        std::memcpy(file.data() + sizeof(header), &lzo, sizeof(lzo));
        Check(mob_proto::ValidateFile(file.data(), file.size(), out), "unencrypted input rejected");
        lzo.compressedSize = 100;
        std::memcpy(file.data() + sizeof(header), &lzo, sizeof(lzo));
        Check(!mob_proto::ValidateFile(file.data(), file.size(), out), "oversized compressed input accepted");
    }
}

int main()
{
    for (int level : {1, 124, 125, 255, 256, 300, 65535})
        Check(level_rules::DeltaIndex(level, level) == 15, "same-level delta failed");
    Check(level_rules::DeltaIndex(300, 255) == 0, "level 300 player was capped at 255");
    Check(level_rules::DeltaIndex(1, 65535) == 30 && level_rules::DeltaIndex(65535, 1) == 0,
        "delta failed at 16-bit extremes");
    for (int player = 1; player <= 300; ++player)
        for (int mob = 1; mob <= 300; ++mob)
            Check(level_rules::DeltaIndex(player, mob) >= 0 && level_rules::DeltaIndex(player, mob) < 31,
                "delta left the percent table");
    Check(level_rules::ScaleExp(1500000000, 110) == 1650000000, "EXP multiplication overflow");
    Check(level_rules::ScaleExp(1500000000, 200) == 2147483647, "EXP saturation failed");
    Check(level_rules::AddExpBonus(1500000000, 50) == 2147483647, "bonus overflow");
    Check(level_rules::AddExpBonus(101, 20) == 121, "bonus rounding changed");
    Check(level_rules::ScaleExp(100, 0) == 0 && level_rules::AddExpBonus(100, -200) == 0,
        "negative EXP escaped");
    Check(level_rules::StatPoints(1, 0) == 0 && level_rules::StatPoints(124, 3) == 372,
        "pre-cap stat progression changed");
    for (int level : {125, 126, 255, 256, 300})
        for (int step = 0; step <= 3; ++step)
            Check(level_rules::StatPoints(level, step) == 372, "stat reset differs at cap");
    Check(level_rules::StatPoints(0, 3) == 0 && level_rules::StatPoints(124, 255) == 372,
        "invalid stat state unbounded");
    CheckRoundTrip<mob_proto::LegacyTable>(255, mob_proto::LegacyMagic);
    for (unsigned level : {255, 256, 300, 65535})
        CheckRoundTrip<mob_proto::MobTable>(level, mob_proto::Magic);
    mob_proto::MobTable dummy{};
    Check(!mob_proto::DecodeRecord(&dummy, sizeof(dummy), mob_proto::LegacyMagic, dummy), "wrong ABI accepted");
    CheckHeaders();
    std::cout << "Level 300, EXP/stat boundaries and legacy/new mob proto regression checks passed\n";
}
