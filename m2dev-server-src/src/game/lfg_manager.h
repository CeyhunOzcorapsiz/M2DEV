#pragma once
#ifdef ENABLE_LFG
#include <unordered_map>
#include <vector>
#include "../common/lfg.h"

// D2.2 Grup Bulucu on this core. Joining is always a normal party invite from the leader.
class CLfgManager : public singleton<CLfgManager>
{
public:
	void Handle(LPCHARACTER ch, const Lfg::Request& request);

private:
	struct Listing
	{
		uint32_t id = 0;
		DWORD leaderPid = 0;
		uint8_t goal = 0, classes = 0;
		uint16_t minLevel = 1;
		char note[Lfg::NoteLen]{};
		time_t expiresAt = 0;
		std::vector<DWORD> applicants;
	};

	void Prune();
	Listing* Find(uint32_t id);
	Listing* FindByLeader(DWORD pid);
	uint8_t Create(LPCHARACTER ch, const Lfg::Request& request);
	uint8_t Apply(LPCHARACTER ch, uint32_t listing);
	uint8_t Answer(LPCHARACTER leader, DWORD applicant, bool accept);
	void Send(LPCHARACTER ch, uint32_t sequence, uint8_t action, uint8_t status);

	std::vector<Listing> m_listings;
	std::unordered_map<DWORD, DWORD> m_lastRequest;
	uint32_t m_nextId = 1;
};
#endif
