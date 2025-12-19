"""
Configuration file for Instagram Reel Generator
Tracks file sizes and storage limits
"""

from pathlib import Path

# Directories
BASE_DIR = Path(__file__).parent.parent  # Go up to project root
SCRIPTS_DIR = BASE_DIR / "scripts"  # Script text files
AUDIO_DIR = BASE_DIR / "audio_files"  # Permanent audio storage
BACKGROUNDS_DIR = BASE_DIR / "backgrounds"
OUTPUT_DIR = BASE_DIR / "output_reels"
TEMP_AUDIO_DIR = BASE_DIR / "temp_audio"
MUSIC_DIR = BASE_DIR / "assets" / "music"

# Video Settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
VIDEO_DURATION_MIN = 15  # seconds
VIDEO_DURATION_MAX = 90  # seconds

# Text Overlay Settings
TEXT_FONT_SIZE = 70
TEXT_COLOR = 'white'
TEXT_STROKE_COLOR = 'black'
TEXT_STROKE_WIDTH = 3
TEXT_MAX_WIDTH = 950  # pixels

# TTS Settings
TTS_VOICES = [
    "en-US-GuyNeural",      # Male voice
    "en-US-JennyNeural",    # Female voice
    "en-US-AriaNeural",     # Female voice
    "en-US-ChristopherNeural",  # Male voice
]

# ElevenLabs TTS Settings (Premium Quality)
ELEVENLABS_API_KEY = "REDACTED"
ELEVENLABS_VOICE_ID = "pNInz6obpgDQGcFmaJgB"  # Adam - natural conversational voice
# Alternative voices:
# "21m00Tcm4TlvDq8ikWAM" - Rachel (default female)
# "pNInz6obpgDQGcFmaJgB" - Adam (natural male) 
# "EXAVITQu4vr4xnSDxMaL" - Bella (young female)
# "TxGEqnHWrfWFTfGW9XjX" - Josh (young male)

# File Size Limits (for monitoring)
# ⚠️ STORAGE MONITORING - Track these sizes
MAX_BACKGROUND_SIZE_MB = 100  # Per background video
MAX_REEL_SIZE_MB = 20         # Per generated reel
MAX_AUDIO_SIZE_MB = 2         # Per TTS audio file
WARN_TOTAL_BACKGROUNDS_GB = 5  # Warning when backgrounds folder exceeds this
WARN_TOTAL_REELS_GB = 10      # Warning when output folder exceeds this

# Content Templates - Extended for 20+ second videos
TEMPLATES = {
    "would_you_rather": [
        "Okay, this is a tough one. Would you rather have {option1}, or {option2}? Think about it for a second. Both options have their pros and cons. Like, on one hand, {option1} would be amazing because you'd never have to worry about certain things. But on the other hand, {option2} could completely change your life in a different way. So what's it gonna be? Comment your choice below and let me know why!",
        "Here's a crazy would you rather question for you. Would you rather be able to {option1}, or would you rather {option2}? Now I know what you're thinking - both sound pretty wild. But seriously, imagine having the power to {option1}. That would be insane! Or you could go with {option2}, which honestly sounds just as incredible. Drop a comment and tell me which one you'd pick!",
        "Alright, time for a tough decision. Would you rather {option1} or {option2}? I've been thinking about this one all day and I still can't decide. Like, {option1} would solve so many problems, but {option2} opens up so many possibilities. What do you think? Let me know in the comments which one you'd choose and why!",
    ],
    "facts": [
        "Here's a mind-blowing fact that most people don't know. Did you know that {fact}? Yeah, that's actually true! When I first learned this, I couldn't believe it. It just shows how crazy our world really is. There's so much stuff happening around us that we never even think about. Nature is absolutely wild when you really look into it. If you found this interesting, drop a like and follow for more crazy facts like this!",
        "Okay so this fact is going to blow your mind. Apparently, {fact}. I know, I know, it sounds completely made up, but it's actually real. Scientists have known about this for years but it's not something they teach you in school. The more you learn about the world, the more you realize how little we actually know. Pretty crazy right? Comment if you knew this already or if this is news to you!",
        "Fun fact that will make you question everything: {fact}. When you really think about it, this changes your whole perspective. Like, we go through life thinking we know how things work, but then you learn something like this and it's like wait, what? The universe is full of surprises. Make sure to follow for more interesting facts that'll make you go wow!",
    ],
    "hot_takes": [
        "Okay controversial opinion incoming, and I know I'm gonna get hate for this. But here it is: {opinion}. I said it. And before you come at me in the comments, just hear me out for a second. I've thought about this a lot, and honestly, it makes total sense when you really break it down. Most people just follow what everyone else thinks without questioning it. But if you actually stop and think about it logically, you'll see what I mean. So yeah, that's my take. Agree or disagree? Let me know!",
        "Hot take alert! Ready for this? {opinion}. Now I already know half of you are gonna be mad at this, but that's okay. Someone needs to say it. The truth is, most people are just afraid to admit this because they don't want to go against the crowd. But come on, deep down you know it's true. You might not want to say it out loud, but you're thinking it. Drop a comment if you agree, or if you think I'm completely wrong!",
        "Unpopular opinion that needs to be said: {opinion}. Look, I get it, this isn't what people want to hear. But here's the thing - just because something is unpopular doesn't mean it's wrong. I've been on both sides of this argument, and honestly, when you look at it objectively, this is the only answer that makes sense. Change my mind in the comments if you think I'm wrong!",
    ],
    "worst_person": [
        "Can we talk about the absolute worst type of person for a second? It's people who {behavior}. Like seriously, what goes through your head when you do this? We all know someone like this, and honestly, it's just so annoying. It's such a simple thing to not do, yet some people still can't help themselves. If you're someone who does this, please, for the love of everything, just stop. Nobody likes it. Everyone is judging you. Just be better. Drop a comment if you agree or if you know someone who's guilty of this!",
        "Red flag alert! If someone {behavior}, run. Just run. I'm not even kidding. This is one of those things that says everything you need to know about a person's character. Like, how hard is it to just be a decent human being? Apparently, for some people, it's impossible. We've all encountered people like this, and they're the actual worst. If you do this, seriously, what's wrong with you? Comment below if you've dealt with people like this!",
        "Okay so here's something that drives me absolutely crazy. People who {behavior}. Why? Just why? There's literally no excuse for this. It takes zero effort to not do this, and yet here we are. These are the same people who wonder why nobody wants to be around them. Like, maybe if you stopped being so inconsiderate, people would actually like you. Just a thought. Am I wrong? Let me know in the comments!",
    ],
    "reddit_stories": [
        "Alright, story time from Reddit and this one is absolutely insane. So basically, {story_hook}. I know, right? Just wait, it gets crazier. So after that happened, things started getting really weird. You won't believe what happens next. The whole situation just spiraled out of control. People in the comments were going absolutely wild trying to figure out what to do. Some said one thing, others said the complete opposite. It was chaos. What would you do in this situation? Drop a comment and let me know your thoughts!",
        "You guys need to hear this Reddit story because it's wild. It all started when {story_hook}. Now at first, I thought this was going to be a normal story, but oh boy was I wrong. Things took such a crazy turn. The update that came later was even more shocking. I'll probably make a part two about what happened after because there's so much more to this. But yeah, that's the situation. What's your take? AITA or not? Let me know!",
        "Reddit story that had everyone divided. So the original poster said that {story_hook}, and honestly, I couldn't believe what I was reading. Half the comments said they were completely in the right, the other half said they were totally in the wrong. It turned into this huge debate with thousands of comments arguing back and forth. The crazy part is, we never found out what actually happened in the end. But based on what we know, what do you think? Comment your opinion!",
    ]
}

# Template Variables for Content Generation
WOULD_YOU_RATHER_OPTIONS = [
    ("unlimited money but never use social media again", "be internet famous but broke"),
    ("read minds but can't turn it off", "be invisible but only when no one is looking"),
    ("fight 100 duck-sized horses", "fight 1 horse-sized duck"),
    ("live in the past with all your current knowledge", "live in the future with no knowledge of what's coming"),
    ("have the ability to fly but only 5 feet off the ground", "have the ability to turn invisible but your clothes don't turn invisible"),
    ("speak every language fluently", "be able to talk to animals"),
    ("never have to sleep again", "never have to eat again"),
    ("know when you're going to die", "know how you're going to die"),
]

FACTS = [
    "honey never spoils and archaeologists have found 3000 year old honey in Egyptian tombs that's still perfectly edible",
    "octopuses have three hearts, nine brains, and blue blood, making them one of the most alien creatures on Earth",
    "a cloud can weigh over a million pounds, which is about the same as 100 elephants",
    "bananas are berries but strawberries aren't, which completely contradicts everything we've been taught",
    "there are more stars in the universe than grains of sand on all of Earth's beaches combined",
    "the human brain uses about 20% of the body's energy despite being only 2% of its weight",
    "there's enough DNA in your body to stretch from the sun to Pluto and back 17 times",
    "sharks have been around longer than trees, existing for over 400 million years",
]

HOT_TAKES = [
    "pineapple belongs on pizza and anyone who disagrees is just close-minded and hasn't tried the right combination",
    "cereal is a soup and I will die on this hill, because it's literally a liquid with solid ingredients in a bowl",
    "the book is not always better than the movie, sometimes the movie actually improves on the story",
    "dogs are objectively better than cats as pets and it's not even close when you consider loyalty and companionship",
    "water is definitely wet, and anyone who says otherwise is just being contrarian for the sake of argument",
]

BEHAVIORS = [
    "talks loudly during movies in the theater even after people ask them to be quiet",
    "doesn't return their shopping cart to the corral and just leaves it in the parking spot",
    "plays music out loud on public transport without headphones like everyone wants to hear their playlist",
    "doesn't use turn signals when driving and acts like it's everyone else's problem to figure out where they're going",
    "chews with their mouth open at restaurants and makes disgusting noises while eating",
    "cuts in line like their time is more valuable than everyone else who's been waiting",
]

STORY_HOOKS = [
    "my roommate ate all my leftovers that I was saving for dinner and then said I was overreacting when I got upset about it",
    "I found out my best friend has been secretly dating my ex behind my back for the past three months",
    "my boss asked me to work on my scheduled day off for free and got mad when I said no",
    "I caught my neighbor stealing my WiFi password and using it for six months without asking",
    "my parents showed up to my apartment unannounced and redecorated my entire living room while I was at work",
]
