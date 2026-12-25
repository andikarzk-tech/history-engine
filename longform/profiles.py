"""Long-form profile for How They Lived (theme from the best Shorts, checked 24 Dec 2026). Engine: longform/lf.py (shared with Parallel Earth studio)."""
import os

NO_TEXT = 'wide 16:9 landscape composition, no text, no letters, no words, no logos, no watermark'

PROFILES = {
    'htl': dict(
        key='htl', name='How They Lived', channel_check='@howtheylived1800s',
        minutes='7-9', min_words=1000, max_words=1450, speed=1.0, fact_check=True,
        about='Everyday life in the past: the strange jobs, routines and tricks ordinary people used before modern technology.',
        theme='FORGOTTEN JOBS & DAILY LIFE BEFORE MODERN TECHNOLOGY: one everyday need per video (waking up, light at night, keeping food cold, '
              'clean water, sending messages, keeping warm...) and the jobs, tools and habits people used for it in the past, '
              'from ancient times to the 1900s, ending with the invention that replaced them.',
        proof='"The Human Alarm Clocks" (knocker-uppers, 961 views) and "Romans Stamped Their Bread" (336 views) are the top Shorts, '
              'and half of the viewers watch them to the end: people love weird real jobs and how normal people solved daily problems.',
        narrator='warm storyteller, a little playful, puts the viewer into the past ("Imagine it is 1850 and you have to be at the mill by 6...").',
        facts_rule='History only from solid sources (museums, universities, Britannica, BBC History). Give dates and places. '
                   'Say "probably" or "historians think" when something is uncertain. No invented anecdotes presented as fact.',
        title_rule='Concrete and curious, e.g. "How People Woke Up Before Alarm Clocks" or "The Jobs That Vanished When ... Was Invented".',
        visuals=['art', 'card'], mix={'art': 85, 'card': 15}, max_sims=0,
        art_style=('flat 2D cartoon illustration, clean bold outlines, warm muted storybook colours, historically accurate clothes, buildings and tools, '
                   'everyday people at work in the past, ' + NO_TEXT),
        voice='am_michael', accent=(235, 175, 80), music='calm', category='27', slot=(6, '08:00'),
        refresh_token=lambda: os.environ.get('YT_REFRESH_TOKEN', '').strip(),
        tags=['history', 'how people lived', 'daily life in the past', 'forgotten jobs', 'How They Lived', 'victorian', 'history documentary'],
        hashtags=['#history', '#historyfacts', '#howtheylived'],
        desc_footer='How They Lived - how ordinary people solved everyday problems in the past. One long story every week. Illustrations are AI-made; narration is an AI voice.'),
}
