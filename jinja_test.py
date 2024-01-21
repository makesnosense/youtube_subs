
from jinja2 import Environment, FileSystemLoader
from youtube_handler import ChannelData
import json


environment = Environment(loader=FileSystemLoader("templates/"))
template = environment.get_template("output.html")

results_filename = "results.html"

channel_ids = ['UCjWy2g76QZf7QLEwx4cB46g','UCzaqqlriSjVyc795m86GVyg', 'UCIPvzknZ9Mulkh1eOY7ru3g']
# are = ChannelData('UCjWy2g76QZf7QLEwx4cB46g')
# lat = ChannelData('UCzaqqlriSjVyc795m86GVyg')


# channels = [ChannelData(i, 10).videos_data for i in channel_ids]
# with open('data.json', 'w') as f:
#     json.dump(channels, f)

with open('data.json', 'r') as f:
    channels = json.load(f)
pass


context = {
    "channels": channels
    }


with open(results_filename, mode="w", encoding="utf-8") as results:
    results.write(template.render(context))



# for student in students:
#     filename = f"message_{student['name'].lower()}.txt"
#     content = template.render(
#         student,
#         max_score=max_score,
#         test_name=test_name
#     )



    # with open(filename, mode="w", encoding="utf-8") as message:
    #     message.write(content)
    #     print(f"... wrote {filename}")