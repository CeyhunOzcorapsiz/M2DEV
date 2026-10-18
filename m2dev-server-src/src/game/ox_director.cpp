#include "stdafx.h"
#ifdef ENABLE_EVENT_CALENDAR
#include <cstdio>
#include <string>
#include "ox_director.h"
#include "OXEvent.h"
#include "char.h"
#include "char_manager.h"
#include "cmd.h"
#include "config.h"
#include "desc.h"
#include "log.h"
#include "questmanager.h"
#include "sectree_manager.h"
#include "utils.h"
#include "../common/length.h"
#include "../common/mailbox.h"

namespace
{
	const char* const kQuestionPath = "conf/ox_quiz_tr.txt";
	constexpr int kMinLevel = 15;
	constexpr size_t kMinQuestions = 10;

	EVENTINFO(ox_director_tick_info)
	{
	};

	EVENTFUNC(ox_director_tick)
	{
		return COxDirector::instance().Tick() ? PASSES_PER_SEC(1) : 0;
	}

	uint32_t Now()
	{
		return static_cast<uint32_t>(get_global_time());
	}
}

COxDirector::COxDirector() : m_tick(nullptr)
{
	Reset();
}

COxDirector::~COxDirector()
{
	m_tick = nullptr;  // the event system is torn down with the core
}

void COxDirector::Reset()
{
	m_phase = OxQuiz::Idle;
	m_round = 0;
	m_answer = OxQuiz::Unknown;
	m_phaseEnds = 0;
	memset(m_question, 0, sizeof(m_question));
}

int COxDirector::LoadQuestions(const char* path, std::string& error)
{
	FILE* fp = fopen(path, "r");
	if (!fp)
	{
		error = std::string("missing ") + path;
		return 0;
	}
	COXEventManager::instance().ClearQuiz();
	char buf[512];
	int lineNo = 0, count = 0;
	while (fgets(buf, sizeof(buf), fp))
	{
		++lineNo;
		std::string line(buf);
		while (!line.empty() && (line.back() == '\n' || line.back() == '\r'))
			line.pop_back();
		if (line.size() >= 3 && static_cast<unsigned char>(line[0]) == 0xEF && static_cast<unsigned char>(line[1]) == 0xBB && static_cast<unsigned char>(line[2]) == 0xBF)
			line.erase(0, 3);
		if (line.empty() || line[0] == '#')
			continue;
		const size_t a = line.find('\t');
		const size_t b = a == std::string::npos ? a : line.find('\t', a + 1);
		if (b == std::string::npos)
		{
			error = std::string(path) + ":" + std::to_string(lineNo) + ": expected level<TAB>O|X<TAB>question";
			fclose(fp);
			return 0;
		}
		const std::string level = line.substr(0, a), answer = line.substr(a + 1, b - a - 1), text = line.substr(b + 1);
		if ((level != "1" && level != "2" && level != "3") || (answer != "O" && answer != "X")
			|| text.empty() || text.size() >= OxQuiz::QuestionLen)
		{
			error = std::string(path) + ":" + std::to_string(lineNo) + ": level 1-3, answer O or X, question 1-159 bytes";
			fclose(fp);
			return 0;
		}
		COXEventManager::instance().AddQuiz(static_cast<unsigned char>(level[0] - '0'), text.c_str(), answer == "O");
		++count;
	}
	fclose(fp);
	return count;
}

bool COxDirector::Start(uint16_t maxPlayers, std::string& reason)
{
	if (IsRunning())
	{
		reason = "already running";
		return false;
	}
	if (!SECTREE_MANAGER::instance().GetMap(OXEVENT_MAP_INDEX))
	{
		reason = "map 113 is not hosted on this core";
		return false;
	}
	if (COXEventManager::instance().GetStatus() != OXEVENT_FINISH)
	{
		reason = "an OX event is already in progress";
		return false;
	}
	std::string error;
	const int loaded = LoadQuestions(kQuestionPath, error);
	if (loaded < static_cast<int>(kMinQuestions))
	{
		reason = error.empty() ? "too few questions" : error;
		COXEventManager::instance().ClearQuiz();
		return false;
	}

	quest::CQuestManager& q = quest::CQuestManager::instance();
	q.RequestSetEventFlag("ox_map_level_min", kMinLevel);
	q.RequestSetEventFlag("ox_map_level_max", gPlayerMaxLevel);
	q.RequestSetEventFlag("ox_map_player_max", MINMAX(2, static_cast<int>(maxPlayers), 200));
	q.RequestSetEventFlag("ox_map_login_counter", 0);
	COXEventManager::instance().SetStatus(OXEVENT_OPEN);

	Reset();
	Enter(OxQuiz::Join, OxQuiz::JoinSeconds);
	BroadcastNotice("Bilgi Yarışması başladı! 5 dakika içinde köydeki Uriel ile katılabilirsin (Sv. 15+).");
	if (!m_tick)
		m_tick = event_create(ox_director_tick, AllocEventInfo<ox_director_tick_info>(), PASSES_PER_SEC(1));
	sys_log(0, "OX_DIRECTOR: started with %d questions, max %u players", loaded, maxPlayers);
	return true;
}

void COxDirector::Enter(OxQuiz::Phase phase, uint16_t seconds)
{
	m_phase = phase;
	m_phaseEnds = Now() + seconds;
	Broadcast();
}

void COxDirector::AskNext()
{
	tag_Quiz quiz{};
	if (m_round >= OxQuiz::MaxRounds || COXEventManager::instance().GetAttenderCount() <= 1
		|| !COXEventManager::instance().PickQuiz(OxQuiz::LevelForRound(static_cast<uint8_t>(m_round + 1)), quiz))
	{
		Finish();
		return;
	}
	++m_round;
	m_answer = quiz.answer ? OxQuiz::O : OxQuiz::X;
	OxQuiz::CopyQuestion(m_question, quiz.Quiz);
	COXEventManager::instance().SetStatus(OXEVENT_QUIZ);
	char notice[64];
	snprintf(notice, sizeof(notice), "Soru %u/%u", m_round, OxQuiz::MaxRounds);
	SendNoticeMap(notice, OXEVENT_MAP_INDEX, true);
	SendNoticeMap(m_question, OXEVENT_MAP_INDEX, true);
	SendNoticeMap("Doğruysa O (doğu), yanlışsa X (batı) tarafına geç.", OXEVENT_MAP_INDEX, false);
	Enter(OxQuiz::Question, OxQuiz::AskSeconds);
}

void COxDirector::Finish()
{
	COXEventManager& ox = COXEventManager::instance();
	ox.SetStatus(OXEVENT_CLOSE);
	m_answer = OxQuiz::Unknown;
	const std::vector<DWORD> winners = ox.GetAttenderPids();
	std::string names;
	int paid = 0;
	for (DWORD pid : winners)
	{
		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid);
		if (!ch || !ch->GetDesc() || ch->GetMapIndex() != OXEVENT_MAP_INDEX)
			continue;
		const int64_t yang = OxQuiz::PayableYang(ch->GetGold(), OxQuiz::RewardYang, GOLD_MAX);
		if (yang > 0)
			ch->PointChange(POINT_GOLD, static_cast<int>(yang), true);
#ifdef ENABLE_MAILBOX
		ch->GiveItemOrMail(OxQuiz::RewardDustVnum, OxQuiz::RewardDustCount, Mailbox::System);
#else
		ch->AutoGiveItem(OxQuiz::RewardDustVnum, OxQuiz::RewardDustCount);
#endif
		LogManager::instance().CharLog(ch, static_cast<DWORD>(yang), "OXEVENT", "AutoWinner");
#ifdef ENABLE_TITLES
		ch->TitleGrant("title.ox");
#endif
		ch->ChatPacket(CHAT_TYPE_INFO, "Bilgi Yarışması ödülün verildi: %lld Yang ve %u Mühür Tozu.", static_cast<long long>(yang), OxQuiz::RewardDustCount);
		if (names.size() < 120)
			names += (names.empty() ? "" : ", ") + std::string(ch->GetName());
		++paid;
	}
	ox.LogWinner();
	ox.ClearQuiz();
	if (paid)
	{
		std::string notice = "Bilgi Yarışması bitti. Kazananlar: " + names;
		BroadcastNotice(notice.c_str());
		snprintf(m_question, sizeof(m_question), "Kazanan: %d oyuncu", paid);
	}
	else
	{
		BroadcastNotice("Bilgi Yarışması kazanansız bitti.");
		OxQuiz::CopyQuestion(m_question, "Kazanan yok");
	}
	Enter(OxQuiz::Result, OxQuiz::ResultSeconds);
	sys_log(0, "OX_DIRECTOR: finished after %u rounds, %d winners paid", m_round, paid);
}

bool COxDirector::Tick()
{
	if (m_phase == OxQuiz::Idle)
	{
		m_tick = nullptr;
		return false;
	}
	const uint32_t now = Now();
	if (now < m_phaseEnds)
	{
		// The HUD counts down by itself; a resync every 5 s keeps the attender count fresh.
		if ((m_phaseEnds - now) % 5 == 0)
			Broadcast();
		return true;
	}
	COXEventManager& ox = COXEventManager::instance();
	switch (m_phase)
	{
		case OxQuiz::Join:
			ox.SetStatus(OXEVENT_CLOSE);
			if (ox.GetAttenderCount() < 2)
			{
				BroadcastNotice("Bilgi Yarışması yeterli katılımcı olmadığı için iptal edildi.");
				OxQuiz::CopyQuestion(m_question, "Yeterli katılımcı yok");
				Enter(OxQuiz::Cancelled, 15);
				return true;
			}
			AskNext();
			return true;
		case OxQuiz::Question:
			// Judge by position exactly as the classic event does; wrong answers leave the field.
			ox.CheckAnswer(m_answer == OxQuiz::O);
			SendNoticeMap(m_answer == OxQuiz::O ? "Doğru cevap: O" : "Doğru cevap: X", OXEVENT_MAP_INDEX, true);
			Enter(OxQuiz::Reveal, OxQuiz::RevealSeconds);
			return true;
		case OxQuiz::Reveal:
			ox.WarpToAudience();
			ox.SetStatus(OXEVENT_CLOSE);
			m_answer = OxQuiz::Unknown;
			AskNext();
			return true;
		case OxQuiz::Result:
		case OxQuiz::Cancelled:
		default:
			Reset();
			Broadcast();            // tell the field the event is over before warping everyone out
			ox.CloseEvent();
			ox.SetStatus(OXEVENT_FINISH);
			m_tick = nullptr;
			return false;
	}
}

void COxDirector::Broadcast()
{
	for (DWORD pid : COXEventManager::instance().GetCharPids())
		if (LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid))
			SendStateTo(ch);
}

void COxDirector::SendStateTo(LPCHARACTER ch)
{
	if (!ch || !ch->GetDesc() || ch->GetMapIndex() != OXEVENT_MAP_INDEX)
		return;
	OxQuiz::State s{};
	s.phase = m_phase;
	s.round = m_round;
	s.answer = m_phase == OxQuiz::Reveal ? m_answer : static_cast<uint8_t>(OxQuiz::Unknown);
	s.attenders = static_cast<uint16_t>(MIN(COXEventManager::instance().GetAttenderCount(), 65535u));
	const uint32_t now = Now();
	s.secondsLeft = static_cast<uint16_t>(m_phaseEnds > now ? MIN(m_phaseEnds - now, 65535u) : 0);
	if (m_phase == OxQuiz::Question || m_phase == OxQuiz::Reveal || m_phase == OxQuiz::Result || m_phase == OxQuiz::Cancelled)
		OxQuiz::CopyQuestion(s.question, m_question);
	ch->GetDesc()->Packet(&s, sizeof(s));
}
#endif
