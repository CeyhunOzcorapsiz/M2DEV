#pragma once
#ifdef ENABLE_PLAYER_SAVE_SESSION_GUARD
#include <cstdint>
#include <unordered_map>

namespace PlayerSaveSession
{
struct Identity { uint32_t peer; uint32_t handle; uint32_t account=0; };
class Registry
{
public:
    bool Bind(uint32_t player, uint32_t peer, uint32_t handle,uint32_t account=0)
    {
        if (!player || !peer || !handle) return false;
        sessions_[player] = {peer, handle,account};
        return true;
    }
    bool Accept(uint32_t player, uint32_t peer, uint32_t handle) const
    {
        const auto found = sessions_.find(player);
        // Legacy DB reconnect SETUP has no player/descriptor identity. Preserve
        // existing saves until a successful PLAYER_LOAD establishes a binding.
        // This is not the strict V2 persistent revision/epoch handshake.
        if (found == sessions_.end()) return true;
        return found->second.peer == peer && found->second.handle == handle;
    }
    bool Bound(uint32_t player,uint32_t peer,uint32_t handle) const {
        return sessions_.find(player)!=sessions_.end() && Accept(player,peer,handle);
    }
    uint32_t Account(uint32_t player)const {auto it=sessions_.find(player);return it==sessions_.end()?0:it->second.account;}
    void RemovePeer(uint32_t peer)
    {
        for (auto it = sessions_.begin(); it != sessions_.end();)
            if (it->second.peer == peer) it = sessions_.erase(it);
            else ++it;
    }
private:
    std::unordered_map<uint32_t, Identity> sessions_;
};
}
#endif
