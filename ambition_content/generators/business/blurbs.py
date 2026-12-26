"""The development blurb of each room of the Business dimension: where the
room is, when the scene is, and one fact of the place that the room should
show (`docs/planning/game/business-dimension.md`).

`make_specs.py` writes each blurb as two `DebugLabel`s of category `Room`
under the room's title. Capital is made up; its facts are the fiction's,
and each one is something a player can see in the room.
"""

#: Room id -> (where and when, a fact).
BLURB = {
    "business_founders_plaza": (
        "WHERE: Founders' Plaza, Capital, the Business dimension. WHEN: the golden hour of a long working day.",
        "FACT: the gate stands by the Founder's fountain; the records clerks picket under his statue."),
    "business_records_processing": (
        "WHERE: Records & Processing, east of the plaza. WHEN: the same afternoon, the floor half-staffed.",
        "FACT: every form in Capital comes through here, is stamped, and goes back out to be filled in again."),
    "business_college_lecture_hall": (
        "WHERE: Lecture Hall 101, Capital Business College. WHEN: the afternoon lecture.",
        "FACT: the college teaches Synergy, one lecture, again and louder."),
    "business_arms_length_lane": (
        "WHERE: Arm's Length Lane, west of the plaza. WHEN: the same evening, the offices still lit.",
        "FACT: Sybil & Associates has the tallest building on the lane and one sign."),
    "business_supply_row": (
        "WHERE: Supply Row, west of Arm's Length Lane. WHEN: the same evening, the last delivery in.",
        "FACT: each thing that an office runs out of leaves Capital from these three doors."),
    "business_slop_campus": (
        "WHERE: the campus of Slop Solutions, at the west end of Capital. WHEN: the same evening, all shifts in.",
        "FACT: the firm is judged on quantity. The fountain is product."),
    "business_exchange_street": (
        "WHERE: Exchange Street, east of Records. WHEN: the same evening, after the bell.",
        "FACT: two bulls and one bear: the market is up."),
    "business_write_off": (
        "WHERE: the Write-Off, under Exchange Street. WHEN: the same evening; it is always evening here.",
        "FACT: what the city above has no more use for is used again here."),
    "business_paper_trail": (
        "WHERE: the Paper Trail, under Records & Processing. WHEN: the same evening.",
        "FACT: the paper that falls is from the shredder upstairs."),
}
