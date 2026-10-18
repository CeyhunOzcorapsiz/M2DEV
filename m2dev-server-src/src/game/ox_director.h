#pragma once
#ifdef ENABLE_EVENT_CALENDAR
#include <string>
#include "../common/ox_quiz.h"

// C4.2: runs one OX event from start to finish without a GM, on the core that hosts map 113.
// The classic COXEventManager still owns the attender lists, the O/X judging and the warps.
class COxDirector : public singleton<COxDirector>
{
public:
	COxDirector();
	~COxDirector();

	// Opens the join window. False when map 113 is not on this core, an event is already
	// running (also a GM-run one) or no question could be loaded.
	bool Start(uint16_t maxPlayers, std::string& reason);
	bool IsRunning() const { return m_phase != OxQuiz::Idle; }
	bool Tick();                            // once per second; false once the event is over
	void SendStateTo(LPCHARACTER ch);       // on entering map 113

	// Loads share/conf/ox_quiz_tr.txt into the OX manager: level<TAB>O|X<TAB>question.
	static int LoadQuestions(const char* path, std::string& error);

private:
	void Broadcast();
	void Enter(OxQuiz::Phase phase, uint16_t seconds);
	void AskNext();
	void Finish();
	void Reset();

	OxQuiz::Phase m_phase;
	uint8_t m_round;
	uint8_t m_answer;
	uint32_t m_phaseEnds;                   // get_global_time() when the current phase ends
	char m_question[OxQuiz::QuestionLen];
	LPEVENT m_tick;
};
#endif
