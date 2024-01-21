import json
import re
from urllib.request import urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from datetime import timedelta

class ChannelData:
    def __init__(self, channel_id: str, videos_limit: int = 50) -> None:
        self._channel_id = channel_id
        self.videos_limit = videos_limit
        self._base_url = 'https://youtube.googleapis.com/youtube/v3/'
        self.__tk = self._get_token_()
        self._shorts_playlist_id = f'UUSH{self._channel_id[2:]}'
        self._unfetched_shorts_ids_left = True
        self._shorts_next_page_token = ''
        self._uploads_playlist_id = f'UU{self._channel_id[2:]}'
        self._unfetched_uploads_ids_left = True
        self._uploads_next_page_token = ''
        self._shorts_ids = []
        self._videos_ids = []
        self._pages_fetched = 0
        self.fetch_videos()
        self.videos_data = list(self.fetch_video_details())
    
    def _get_token_(self):
        with open('yt_api.txt', 'r') as token_file:
            tk = token_file.read()
        return tk
    
    def get_playlist_items_request_url(self, playlist_id, next_page_token):
        resource = 'playlistItems'
        params = {'part': 'contentDetails',
                  'maxResults': 50,
                  'playlistId': playlist_id,
                  'key': self.__tk,
                  'pageToken': next_page_token
                 }
        return f"{self._base_url}{resource}?{urlencode(params)}"

    def fetch_50_shorts(self):
        if not self._unfetched_shorts_ids_left > 0:
            return
        request_url = self.get_playlist_items_request_url(self._shorts_playlist_id, self._shorts_next_page_token)
        try:
            with urlopen(request_url) as response:
                playlist_data = json.load(response)

            self._shorts_ids.extend([i['contentDetails']['videoId'] for i in playlist_data['items']]) 
            self._unfetched_shorts_ids_left = playlist_data['pageInfo']['totalResults'] - len(self._shorts_ids)
            
            self._shorts_next_page_token = playlist_data.get('nextPageToken')
            
        except HTTPError as e:
            if e.code == 404:
                print(f"HTTP 404 Error: shorts playlist not found for channel {self._channel_id}")
                self._unfetched_shorts_ids_left = 0
            else:
                raise e

    def fetch_50_uploads(self):
        request_url = self.get_playlist_items_request_url(self._uploads_playlist_id, self._uploads_next_page_token)
        with urlopen(request_url) as response:
            playlist_data = json.load(response)
        self._videos_ids.extend([i['contentDetails']['videoId'] for i in playlist_data['items'] if i['contentDetails']['videoId'] not in self._shorts_ids])
        self._unfetched_uploads_ids_left = playlist_data['pageInfo']['totalResults'] - (len(self._shorts_ids) + len(self._videos_ids))
        self._uploads_next_page_token = playlist_data.get('nextPageToken')
        if not self._uploads_next_page_token:
            self._unfetched_uploads_ids_left = 0
    
    def fetch_videos(self):
        while (len(self._videos_ids) < self.videos_limit 
               and self._unfetched_uploads_ids_left > 0
               and self._pages_fetched <= 50):
            self.fetch_50_shorts()
            self.fetch_50_uploads()
            self._pages_fetched += 1

    def fetch_video_details(self):
        resource = 'videos'
        for chunk in self.chunks(self._videos_ids[:self.videos_limit], 50):
            params = {'part': 'contentDetails,snippet,liveStreamingDetails',
                        'key': self.__tk,
                        'id': ','.join(chunk)
                        }
            request_url = f"{self._base_url}{resource}?{urlencode(params)}"
            with urlopen(request_url) as response:
                video_details_data = json.load(response)
                for item in video_details_data.get('items', []):
                    yield {'id': item['id'],
                           'title': item['snippet']['title'],
                           'publishedAt': item['snippet']['publishedAt'],
                           'liveBroadcastContent': item['snippet']['liveBroadcastContent'],
                           'duration': int(self.parse_duration(item['contentDetails']['duration']).total_seconds()//60),
                           'scheduledStartTime': item.get('liveStreamingDetails', {}).get('scheduledStartTime', {})
                           }
    @staticmethod
    def chunks(lst, n):
        for i in range(0, len(lst), n):
            yield lst[i:i+n]

    @staticmethod
    def parse_duration(duration):
        if duration == 'P0D':
            return timedelta(days=0)
        pattern = re.compile(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?')
        match = pattern.match(duration)

        hours = int(match.group(1)) if match.group(1) else 0
        minutes = int(match.group(2)) if match.group(2) else 0
        seconds = int(match.group(3)) if match.group(3) else 0
        
        return timedelta(hours=hours, minutes=minutes, seconds=seconds)

# are = ChannelData('UCjWy2g76QZf7QLEwx4cB46g', 10)

#are = ChannelData('UCL1vh3zWuqy_HMVfoKb1Qcw')    



pass

# channel_data['items'][0]
#res = requests.get("https://youtu.be/4xDzrJKXOOY")

#res = requests.get(f"https://youtube.googleapis.com/youtube/v3/search?part=snippet&channelId=UCS4aVDaOvIK0-3voQv49pKQ&maxResults=50&order=date&safeSearch=none&key={tk}")

#playlists = requests.get(f"https://www.googleapis.com/youtube/v3/channels?forUsername=arestovych&key={tk}&part=contentDetails")

#pd.DataFrame.from_records([i['snippet'] for i in res.json()['items']])
# soup = BeautifulSoup(res.content, 'html.parser')

pass



#streams = streamlink.streams("https://youtu.be/4xDzrJKXOOY")

#streams = streamlink.streams("https://youtu.be/ioB1iXgsQXQ")

# pattern = re.compile(r'"hlsManifestUrl":"([^"]*)"')

# pass
# # a_stream = streams['best']

# sys.open(['/Applications/VLC.app/contents/MacOS/vlc', a_stream.url])
# pass

# os.system('streamlink https://youtu.be/4xDzrJKXOOY best')
# pass ÆÆÚÆ¿¿˘Ú 

