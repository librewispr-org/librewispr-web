"""The meeting: who says what, and on which slide. Read out by Kokoro, a free voice model, on this computer."""
CAST = {"Ellie": (3, 1.0), "Rex": (14, 1.0), "Victor": (26, 1.05)}
# (who, words, pause before in seconds, the slide that is shown from here on)
LINES = [
    ("Ellie", "Good morning, everybody. Let's go through what is left for version two point four.", 0.0, 1),
    ("Ellie", "Three things are still open. The German translation is at eighty two percent. The installer for Windows is being tested. And the crash when printing is fixed, but somebody has to review it.", 0.7, 2),
    ("Rex", "I can review the printing fix. I will do it tomorrow.", 0.5, 2),
    ("Victor", "The translators asked me for one more week. I told them that January eleventh is fine.", 0.5, 2),
    ("Ellie", "Good. Then let's look at the schedule. We test from January fourth to January eighth, and we release on Thursday, January fourteenth.", 0.5, 3),
    ("Rex", "Do we make the packages for Debian and Fedora on the same day?", 0.5, 3),
    ("Ellie", "Yes, on the same day. Victor, can you write the announcement?", 0.4, 3),
    ("Victor", "Sure. I'll send a draft by January twelfth.", 0.4, 3),
    ("Ellie", "Great, then that is decided. One question is still open. Do we keep supporting Windows ten?", 0.5, 3),
    ("Rex", "Let's ask on the mailing list before we decide that.", 0.5, 3),
    ("Ellie", "All right. Thank you, everybody.", 0.4, 3),
]
