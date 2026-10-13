import json

from jinja2 import Environment, FileSystemLoader

from app.youtube_handler import ChannelData

DOWNLOAD_NEW = True

if DOWNLOAD_NEW:
    with open('channels_list.txt', 'r') as f:
        channel_ids = [_.strip() for _ in f.read().split(',')]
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

results_filename = "results.html"
#writing html template
with open(results_filename, mode="w", encoding="utf-8") as results:
    results.write(template.render(context))
