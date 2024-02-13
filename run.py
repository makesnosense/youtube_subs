from jinja2 import Environment, FileSystemLoader
from youtube_handler import ChannelData
import json


DOWNLOAD_NEW = True


if DOWNLOAD_NEW:
    #channel_ids = ['UCjWy2g76QZf7QLEwx4cB46g','UCzaqqlriSjVyc795m86GVyg', 'UCIPvzknZ9Mulkh1eOY7ru3g','UCBu_DN7d4vBaoLR5Gji-ZJQ']
    #channel_ids = ['UCjWy2g76QZf7QLEwx4cB46g']
    channel_ids = ['UCjWy2g76QZf7QLEwx4cB46g','UCzaqqlriSjVyc795m86GVyg', 'UCIPvzknZ9Mulkh1eOY7ru3g', 'UCWAIvx2yYLK_xTYD4F2mUNw', 
                   'UC27xVq5UM3j7hM58R3ormpQ', 'UC7GcUuO8Z8OBWvJLtQ4d3Sw','UCyNtlmLB73-7gtlBz00XOQQ', 'UCh7mPzLUaRZ66CWUpEuiogw',
                   'UCrONijeYeTyDolDXxOhrfXw']
    channels = [ChannelData(id, 10).videos_data for id in channel_ids]
    with open('data.json', 'w') as f:
        json.dump(channels, f)
else:
    with open('data.json', 'r') as f:
        channels = json.load(f)



all_videos = []
for channel in channels:
    for video in channel:
        all_videos.append(video)

all_videos = sorted(all_videos, key=lambda item: item['raw_date_time'], reverse=True)



environment = Environment(loader=FileSystemLoader("templates/"))
template = environment.get_template("output.html")

results_filename = "results.html"
context = {
    "channels": channels,
    "all_videos": all_videos
    }

#writing html template
with open(results_filename, mode="w", encoding="utf-8") as results:
    results.write(template.render(context))
