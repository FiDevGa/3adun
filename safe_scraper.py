import requests
from bs4 import BeautifulSoup
import time
import io

# Configurations for up to 10 unique channels, custom names, and webhooks
TARGETS = [
    {
        "channel": "alanshitaleama1", 
        "display_name": " الأنشطَة العامَّة", 
        "webhook": "https://discord.com/api/webhooks/1522549165387677696/4Q-iwfB_kxUW_CD8eE8IABXbC8CKV9lnA7I9jzgiJaHrC2xvrtmjHNxJdmMTPwaKgody"
    },
    {
        "channel": "alsayed_ah", 
        "display_name": "قناة أحمد بن يوسف السيد", 
        "webhook": "https://discord.com/api/webhooks/1522547502065385572/eO7U4WjnDQH7mYWjPCegy3swsA3JRYiFXJ5BohENg1YQBRNUa5vZ6UDFAf9-zof5Getk"
    },
    {
        "channel": "khawatir_alsayed", 
        "display_name": "خواطر وماجريات | أحمد السيد", 
        "webhook": "https://discord.com/api/webhooks/1522551780620243024/NNcI0W8s49OwJnyfJrKnypPPkSpgFFR2c1670iHSzW4M7OGtEqSV6VGO97FXcO1uW9Qa"
    },
    {
        "channel": "manhajiyyat", 
        "display_name": "مَنهجيّات", 
        "webhook": "https://discord.com/api/webhooks/1522548257488633908/afJWtnqMy5Okf4xH7tBfzbHzvjwHoW9TG_WuNpaF9Q7HVi_1QW-m7DX7DHO2TdtoFoBQ"
    },
    {
        "channel": "aa2dun", 
        "display_name": "عائدون", 
        "webhook": "https://discord.com/api/webhooks/1522550448756887593/04BhdXLd2PyHayed9ogEP-O7khjgsrffLviN2v3CvtaCNqS96TzcLLcZhGy3yfnPfzm6"
    },
    {
        "channel": "aladwey", 
        "display_name": "الشيخ مصطفى العدوي", 
        "webhook": "https://discord.com/api/webhooks/1522561503071309994/J67v3_nLkvqghK0rG8_cR50Ze-xlZhexwh9FKmaNxqls5L3IC5Fxec-IAFUYphQhF5s5"
    },
    {
        "channel": "almoslih", 
        "display_name": "بوصلة المصلح | أحمد السيد", 
        "webhook": "https://discord.com/api/webhooks/1522578730281603232/pdbvWnWKWhkUMQSpGMImNyrywmK9nIfjTP-vdlc6pXW6IDaFFVsOqgWQf-DyIiuqpAAs"
    },
    {
        "channel": "channel_8", 
        "display_name": "اسم القناة الثامنة", 
        "webhook": "https://discord.com/api/webhooks/...8"
    },
    {
        "channel": "channel_9", 
        "display_name": "اسم القناة التاسعة", 
        "webhook": "https://discord.com/api/webhooks/...9"
    },
    {
        "channel": "channel_10", 
        "display_name": "اسم القناة العاشرة", 
        "webhook": "https://discord.com/api/webhooks/...10"
    },
]

print(f"Safe multi-scraper active. Monitoring {len(TARGETS)} channels every 30 seconds...")

last_checked_ids = {target["channel"]: None for target in TARGETS}

while True:
    for target in TARGETS:
        channel_name = target["channel"]
        display_name = target["display_name"]
        webhook_url = target["webhook"]
        
        try:
            url = f"https://t.me/s/{channel_name}"
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            messages = soup.find_all('div', class_='tgme_widget_message_wrap')
            
            if messages:
                if last_checked_ids[channel_name] is None:
                    try:
                        last_checked_ids[channel_name] = int(messages[-1].find('div', class_='tgme_widget_message')['data-post'].split('/')[-1])
                        print(f"[{channel_name}] Initialized tracker at ID: {last_checked_ids[channel_name]}")
                    except Exception:
                        last_checked_ids[channel_name] = 0
                    continue

                for message in messages:
                    try:
                        msg_widget = message.find('div', class_='tgme_widget_message')
                        if not msg_widget or 'data-post' not in msg_widget.attrs:
                            continue
                            
                        msg_id = int(msg_widget['data-post'].split('/')[-1])
                        
                        if msg_id > last_checked_ids[channel_name]:
                            
                            # 1. Parse Plain Text Content
                            text_element = message.find('div', class_='tgme_widget_message_text')
                            message_text = text_element.get_text(separator="\n") if text_element else ""
                            
                            # 2. Parse Image URLs
                            image_element = message.find('a', class_='tgme_widget_message_photo_wrap')
                            image_url = None
                            if image_element and 'style' in image_element.attrs:
                                style = image_element['style']
                                if "background-image:url('" in style:
                                    # FIXED: Corrected syntax error splitting string
                                    image_url = style.split("background-image:url('")[1].split("')")[0]
                            
                            # 3. Detect presence of Documents/Files
                            has_doc = message.find('div', class_='tgme_widget_message_document') is not None

                            if message_text or image_url or has_doc:
                                post_link = f"https://t.me/{channel_name}/{msg_id}"
                                
                                # Build text components orderly
                                content_parts = [f"**منشور جديد من:** {display_name}"]
                                
                                if message_text:
                                    content_parts.append(message_text)
                                
                                # The Telegram URL is strictly placed at the very end of text body
                                content_parts.append(f"🔗 {post_link}")
                                full_content = "\n\n".join(content_parts)
                                
                                # Prepare files payload
                                files = None
                                if image_url:
                                    try:
                                        img_res = requests.get(image_url, timeout=10)
                                        if img_res.status_code == 200:
                                            files = {
                                                "file": ("image.jpg", io.BytesIO(img_res.content))
                                            }
                                    except Exception as img_err:
                                        print(f"Failed to fetch image binary: {img_err}")

                                # If an image was grabbed, send it cleanly using multipart form layout
                                if files:
                                    # Content needs to map to 'content' key within form data field
                                    payload = {"content": full_content}
                                    requests.post(webhook_url, data=payload, files=files)
                                else:
                                    payload = {"content": full_content}
                                    requests.post(webhook_url, json=payload)
                                    
                                print(f"[{channel_name}] Forwarded message ID {msg_id}")
                            
                            last_checked_ids[channel_name] = msg_id
                            
                    except Exception as msg_err:
                        continue
                        
        except Exception as e:
            print(f"Error checking channel {channel_name}: {e}")
            
        time.sleep(1)
        
    time.sleep(30)