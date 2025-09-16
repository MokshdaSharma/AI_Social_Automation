"""
Placeholders: implement publishing later.
These functions should be replaced with real API calls for:
- Instagram (Meta Graph API)
- WordPress / Blog publish API
- YouTube (upload short / set thumbnail)
"""
def publish_instagram(image_path, caption, access_token, ig_account_id):
    # Placeholder — implement using Meta Graph API for Business accounts.
    print("PUBLISH INSTAGRAM: image:", image_path, "caption:", caption)
    return {"status":"ok", "post_id":"12345"}

def publish_blog(title, content, blog_api_token, blog_endpoint):
    print("PUBLISH BLOG", title)
    return {"status":"ok", "url":"https://yourblog.example/"+title.replace(" ","-")}

def publish_youtube_short(video_path, title, description, youtube_credentials):
    print("PUBLISH YOUTUBE SHORT", title)
    return {"status":"ok", "video_id":"abcd1234"}
