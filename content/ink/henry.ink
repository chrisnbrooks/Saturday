// Henry (neighbor): the first talk, through the gap in the backyard fence.
// Christopher's words, from his "Saturday – Writing" doc. Don't change the wording here.
//
// How it moves: hello, then three questions in any order, then one personal question, then one follow-up,
// then the invite. You can say goodbye at any of those steps, and coming back picks up where you stopped.
// Each part adds its own minutes, so leaving early costs less. One full talk is 45 (the "total" below).

VAR henry_invited = false   // true once Henry agrees to come over for dominoes at 7 PM

=== henry_fence ===
# total: 45
{
- henry_invited: -> after_invite
- hello: -> coming_back
- else: -> first_look
}

= first_look
Henry is sitting on his patio, playing dominoes and listening to music, as usual. # minutes: 1
+ [\[Say hello\]]
    -> hello
+ [\[Step away\]]
    -> END

= hello
Pat: Hey, Henry, what’s up? # minutes: 9
Henry: Oh hey there, Patrick! Didn’t see you there. How are you on this fine day?
* [OK, I guess.]
    Pat: Eh, I’m OK. How about you?
    Henry: Me? I’m doing swell. The sun’s shining. Birds are chirping. What more could I ask for?
* [So bored]
    Pat: Ugh, I’m so bored. What about you?
    Henry: Ah, I remember those days, being young and restless. Me? I’m doing well. Thanks for asking.
- -> carry_on

// Works out which step of the talk comes next
= carry_on
{
- follow_up.company or follow_up.id_be_lonely: -> invite
- personal.friends or personal.lonely: -> follow_up
- small_talk.song and small_talk.game and small_talk.weekend: -> personal
- else: -> small_talk
}

= small_talk
* (song) [What song is this?]
    Pat: What are you listening to? # minutes: 5
    Henry: This right here is Mood Indigo by Duke Ellington. It’s a bit before your time. Mine, too, I suppose.
* (game) [How’s your game?]
    Pat: How’s your game going? # minutes: 6
    Henry: Good, good. It’s just something to pass the time.
    Henry: You know, Rosie and I, we used to play every day.
* (weekend) [Weekend plans?]
    Pat: What are you up to this weekend? # minutes: 5
    Henry: Nothing fancy. Just relaxing here and taking it all in. Life moves fast enough.
+ [\[Say goodbye\]]
    -> goodbye_casual
- -> carry_on

= personal
* (friends) [Do you ever have friends over?]
    Pat: Do you ever invite friends over to play dominoes with you? # minutes: 5
    Henry: I only ever played with Rosie. It’s hard to imagine playing with anyone else.
* (lonely) [Do you ever get lonely?]
    Pat: Does it ever get lonely playing dominoes by yourself? # minutes: 5
    Henry: Oh, this place is so full of memories of Rosie and the kids. How could I ever get lonely?
+ [\[Say goodbye\]]
    -> goodbye_casual
- -> carry_on

= follow_up
* (company) [If you want company…]
    Pat: If you’re ever looking for company, there are some people who meet up to play in the park on Sunday. # minutes: 5
    Henry: I’ll have to remember that. Sunday is usually my day for chores, but thank you, Patrick.
* (id_be_lonely) [I’d get lonely.]
    Pat: If it were me, I think I’d get lonely. # minutes: 5
    Henry: It’s always been easy for me to be alone. Maybe too easy sometimes.
+ [\[Say goodbye\]]
    -> goodbye_warm
- -> carry_on

= invite
+ [\[Invite Henry over\]]
    ~ henry_invited = true
    Pat: Would you like to come over here later and play? You’ll have to teach me the rules, though. # minutes: 9
    Henry: That’s a generous offer, but I couldn’t…
    Henry: …I couldn’t do it until after dinner. Is 7 too late?
    Pat: Not at all!
    Henry: Well, 7 it is then! I’ll knock on the gate when I’m ready.
    -> END
+ [\[Say goodbye\]]
    -> goodbye_warm

= goodbye_casual
Pat: I need to go, but let’s talk more later! # minutes: 1
Henry: Thanks for stopping by!
-> END

= goodbye_warm
Pat: I gotta get going, but it’s been nice talking to you. # minutes: 1
Henry: Likewise. Don’t be a stranger now!
-> END

= coming_back
Henry: Nice to see you again, Patrick. # minutes: 1
-> carry_on

= after_invite
Henry: See you later, Patrick! # minutes: 1
-> END
