"""
Prompt Templates for Reddit Content Generation
Contains prompts for different subreddits and content types
"""

# Post prompts for different subreddits
POST_PROMPTS = {
    "funny": {
        "casual": [
            "Write a funny, relatable story about {topic} that would make people laugh. Keep it short and punchy, like something you'd tell a friend. Make it feel authentic and not forced.",
            "Create a humorous observation about {topic} that people can relate to. Write it in a casual, conversational tone like you're chatting with friends.",
            "Tell a funny short story or experience about {topic}. Make it feel real and relatable, not like a joke setup. Keep it under 200 words."
        ],
        "friendly": [
            "Share a lighthearted, funny experience about {topic} that would brighten someone's day. Write it in a warm, friendly tone.",
            "Create a wholesome, funny story about {topic} that people would enjoy sharing with others. Keep it positive and uplifting."
        ]
    },
    
    "todayilearned": {
        "informative": [
            "Write a 'Today I Learned' post about an interesting fact related to {topic}. Start with 'TIL' and make it educational but engaging. Include why this fact is surprising or important.",
            "Create a TIL post about a fascinating discovery or fact about {topic}. Make it informative but accessible to general readers.",
            "Share an interesting, lesser-known fact about {topic} in TIL format. Explain why this information is noteworthy or surprising."
        ],
        "casual": [
            "Write a casual TIL post about something cool you 'learned' about {topic}. Make it sound like genuine discovery, not like you're teaching a lesson."
        ]
    },
    
    "showerthoughts": {
        "casual": [
            "Create a shower thought about {topic} - a random, philosophical, or mind-bending observation that would make people pause and think. Keep it short and thought-provoking.",
            "Write a brief, contemplative observation about {topic} that sounds like something someone would randomly think of in the shower. Make it slightly philosophical or unexpected.",
            "Generate a short, mind-bending thought about {topic} that would make people go 'hmm, that's interesting'. Keep it under 50 words."
        ],
        "friendly": [
            "Create a wholesome shower thought about {topic} that's both thoughtful and relatable. Make it something that would spark positive discussion."
        ]
    }
}

# Comment prompts for different contexts
COMMENT_PROMPTS = {
    "agreement": {
        "casual": [
            "Write a casual comment agreeing with the post about {post_context}. Share a brief personal experience or add a related thought. Keep it conversational and authentic.",
            "Create a supportive comment that builds on the post about {post_context}. Add your own perspective or experience in a friendly way."
        ],
        "friendly": [
            "Write a warm, encouraging comment about {post_context}. Show genuine interest and maybe ask a follow-up question or share a related experience."
        ]
    },
    
    "question": {
        "casual": [
            "Write a curious comment asking a genuine question about {post_context}. Make it sound like you're genuinely interested in learning more.",
            "Create a thoughtful question about {post_context} that would encourage discussion. Keep it friendly and engaging."
        ],
        "informative": [
            "Ask an insightful question about {post_context} that shows you've thought about the topic and want to understand it better."
        ]
    },
    
    "story": {
        "casual": [
            "Share a brief, related personal story or experience about {post_context}. Make it feel authentic and conversational, like you're talking to a friend.",
            "Write a short anecdote related to {post_context}. Keep it relevant and engaging, but not too long."
        ],
        "friendly": [
            "Share a warm, personal story that relates to {post_context}. Make it feel genuine and create a connection with the original poster."
        ]
    },
    
    "helpful": {
        "informative": [
            "Provide helpful information or advice related to {post_context}. Be informative but not preachy. Share knowledge in a friendly way.",
            "Offer useful insights or tips about {post_context}. Make it practical and genuinely helpful."
        ],
        "friendly": [
            "Give friendly, supportive advice about {post_context}. Be encouraging and helpful without being pushy."
        ]
    }
}

# Tone variations
TONE_MODIFIERS = {
    "casual": {
        "style": "conversational, relaxed, like talking to a friend",
        "language": "use contractions, casual phrases, everyday language",
        "length": "keep it concise and to the point"
    },
    
    "friendly": {
        "style": "warm, welcoming, positive and encouraging",
        "language": "use inclusive language, show genuine interest",
        "length": "can be slightly longer to show care and interest"
    },
    
    "informative": {
        "style": "educational but accessible, clear and helpful",
        "language": "use clear explanations, avoid jargon",
        "length": "provide enough detail to be useful"
    }
}

# Content enhancement guidelines
HUMAN_TOUCH_GUIDELINES = {
    "typos": [
        "occasionally replace 'you' with 'u'",
        "sometimes miss apostrophes in contractions (dont, cant, wont)",
        "occasional double letters (sooo, reallly)",
        "sometimes use 'tho' instead of 'though'",
        "occasional lowercase 'i' instead of 'I'"
    ],
    
    "emojis": [
        "😂", "😅", "🤔", "😊", "👍", "❤️", "🙄", "😎", "🤷‍♂️", "💯",
        "😭", "🔥", "✨", "👌", "😍", "🤣", "😢", "🥺", "💪", "🎉"
    ],
    
    "casual_phrases": [
        "lol", "lmao", "tbh", "ngl", "fr", "imo", "ikr", "omg", "wtf", "fml",
        "rn", "af", "smh", "bruh", "yep", "nope", "meh", "oof"
    ]
}
