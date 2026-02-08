import pycountry
import telebot
from telebot import types
import time
from telebot.types import LabeledPrice
import threading
import json
import random
from datetime import timedelta
from datetime import datetime
import string
from faker import Faker
import requests
from bs4 import BeautifulSoup
import vbv 
import os
import inspect

##############################
#Edit Here

#owner
admin = 8361356314  #your Id
owner_us = "@Xr_r4"#put user with @
owner_ln = owner_us.replace("@","")#don't edit here
owner_name = "Saoud"#put name(only one word)

#bot
token = "8352335456:AAEglQG1q5JIeyWKx-Hj-4M5YRUBLbbk_8U"#put your bot token
photo_url = "https://t.me/El_Sisi_Source/10" #photo url in start,etc..


#price
SERVICE_COST_hour = '40'#1 hour price
SERVICE_COST_day = '120'#1 day price
SERVICE_COST_week = '500'#1 week price

alerts = True #تنبيهات كل ما بوابه تجيب Unkown error يتبعتلك اشعار

#Stop Editing
##############################
cache_file = "bin_cache.json"
command_usage = {}
stopuser = {}
bot = telebot.TeleBot(token, parse_mode="HTML")
current_year = datetime.now().year % 100
current_month = datetime.now().month
bot_working=True
time_sleeps = {
    '3D Lookup': 4
}
gate_status = {
    '3D Lookup': 'open'
}

def read_data():
    try:
        with open('data.json', 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return {}

def write_data(data):
    with open('data.json', 'w') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
import re

def reg(cc):
	regex = r'\d+'
	matches = re.findall(regex, cc)
	match = ''.join(matches)
	n = match[:16]
	mm = match[16:18]
	yy = match[18:20]
	cvc = match[20:23]
	if n.startswith("3"):
		n = match[:15]
		mm = match[15:17]
		cvc = match[19:24]
		yy = match[17:19]
	if yy == '20':
		yy = match[18:22]
		cvc = match[22:25]
		if n.startswith("3"):
			n = match[:15]
			mm = match[15:17]
			cvc = match[21:25]
			yy = match[17:21]
	cc = f"{n}|{mm}|{yy}|{cvc}"
	if n.startswith("3"):
		if not re.match(r'^\d{15}$', n):
			return
	else:
		if not re.match(r'^\d{16}$', n):
			return
	if not re.match(r'^\d{3,4}$', cvc):
		return
	return cc
	
def process_bin_info(bin_value):
    try:
        meet_headers = {
            'Referer': 'https://bincheck.io/ar',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Mobile Safari/537.36',
        }

        response = requests.get(f'https://bincheck.io/ar/details/{bin_value}', headers=meet_headers)
        soup = BeautifulSoup(response.text, 'html.parser')

        table1 = soup.find('table', class_='w-full table-auto')
        rows1 = table1.find_all('tr')

        table2 = soup.find_all('table', class_='w-full table-auto')[1]
        rows2 = table2.find_all('tr')

        info = {}
        
        for row in rows1:
            cells = row.find_all('td')
            if len(cells) == 2:
                cell1_text = cells[0].text.strip()
                cell2_text = cells[1].text.strip()
                if cell1_text == 'العلامة التجارية للبطاقة':
                    info['brand'] = cell2_text
                elif cell1_text == 'نوع البطاقة':
                    info['card_type'] = cell2_text
                elif cell1_text == 'تصنيف البطاقة':
                    info['card_level'] = cell2_text
                elif cell1_text == 'اسم المصدر / البنك':
                    info['bank'] = cell2_text

        for row in rows2:
            cells = row.find_all('td')
            if len(cells) == 2:
                cell1_text = cells[0].text.strip()
                if cell1_text == 'اسم الدولة ISO':
                    info['country_name'] = cells[1].text.strip()
                    country = pycountry.countries.get(name=info['country_name'])
                    info['flag'] = country.flag if country else ""
                elif cell1_text == 'عملة البلد ISO':
                    info['currency'] = cells[1].text.strip()

        return info

    except Exception as e:
        return {"error": str(e)}
def save_cache():
    with open(cache_file, "w") as file:
        json.dump(bin_cache, file)

if os.path.exists(cache_file):
    with open(cache_file, "r") as file:
        bin_cache = json.load(file)
else:
    bin_cache = {}
    

def gen_card(bin, exp_m, exp_y, cvv):
    card_number = bin
    for _ in range(15-len(bin)):
        digit = random.randint(0, 9)
        card_number += str(digit)
    digits = [int(x) for x in card_number]
    for i in range(0, 16, 2):
        digits[i] *= 2
        if digits[i] > 9:
            digits[i] -= 9
    total = sum(digits)
    check_digit = (10 - (total % 10)) % 10
    card_number += str(check_digit)
    if exp_m == "":
        exp_m = str(random.randint(1, 12)).zfill(2)
    else:
        exp_m = exp_m.zfill(2)
    if exp_y == "":
        current_year = datetime.datetime.now().year
        random_offset = random.randint(1, 5)
        exp_y = current_year + random_offset
    elif int(exp_y) >= 10 and int(exp_y) <= 99:
        exp_y = "20" + exp_y
    if cvv == "":
        cvv = str(random.randint(0, 999)).zfill(3)
    else:
        cvv = cvv.zfill(3)
    return card_number, exp_m, exp_y, cvv
    
def get_bin_info(bin):
    if bin in bin_cache:
        return bin_cache[bin]
    
    try:
        response = requests.get(f"https://lookup.binlist.net/{bin[:6]}")
        response.raise_for_status()
        data = response.json()
        info = {
            "scheme": data.get("scheme", "").upper(),
            "type": data.get("type", "").upper(),
            "brand": data.get("brand", "").upper(),
            "bank": data.get("bank", {}).get("name", "").upper(),
            "country": data.get("country", {}).get("name", "").upper(),
            "emoji": data.get("country", {}).get("emoji", "")
        }
        bin_cache[bin] = info
        save_cache()
        return info
    except Exception as e:
        print(f"Error fetching BIN info: {e}")
        return {
            "scheme": "",
            "type": "",
            "brand": "",
            "bank": "",
            "country": "",
            "emoji": ""
        }
@bot.message_handler(commands=['set_user'])
def set_user_handler(message):
    if message.from_user.id != admin:
        return
    
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "الاستخدام الصحيح: /set_user <user>")
        return
    
    global owner_us,owner_ln
    user = parts[1]
    
    
    if not user.startswith("@"):
        user = "@" + user

    owner_us = user
    bot.reply_to(message, f"تم تغيير اليوزر إلى {user} بنجاح")
    owner_ln = owner_us.replace("@","")

@bot.message_handler(commands=['set_alerts'])
def set_price_handler(message):
    
    if message.from_user.id != admin:
        return
    

    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "الاستخدام الصحيح: /set_alerts <alerts> ")
        return
    
    status = parts[1]
   
    global alerts
    if status == "True":
    	alerts = True
    	bot.send_message(message.chat.id,text=f"تم تشغيل الاشعارات")
    elif status == "False":
        alerts = False
        bot.send_message(message.chat.id,text=f"تم ايقاف الاشعارات")
    else:
        bot.reply_to(message, "يرجى وضع True او False فقط")


@bot.message_handler(commands=['set_name'])
def set_price_handler(message):
    
    if message.from_user.id != admin:
        return
    

    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "الاستخدام الصحيح: /set_name <name> ")
        return
    
    name = parts[1]
   
    global owner_name
    if name:
        owner_name=name
        bot.send_message(message.chat.id,text=f"تم تغيير الاسم الى {name} بنجاح")
    else:
        bot.reply_to(message, "يرجى وضع الاسم بعد الامر")

@bot.message_handler(commands=['set_price'])
def set_name_handler(message):
    
    if message.from_user.id != admin:
        return
    
    
    parts = message.text.split()
    if len(parts) != 3:
        bot.reply_to(message, "الاستخدام الصحيح: /set_price <period> <value>")
        return
    
    period = parts[1]
    value = parts[2]
    if not value.isdigit():
    	bot.send_message(chat_id=message.chat.id,text="يجب ان يكون رقم صحيح")
    	return 

    global SERVICE_COST_hour, SERVICE_COST_day, SERVICE_COST_week

    if period == "hour":
        SERVICE_COST_hour = value
        bot.reply_to(message, f"تم تغيير سعر اشتراك الساعه إلى {value}")
    elif period == "day":
        SERVICE_COST_day = value
        bot.reply_to(message, f"تم تغيير سعر اشتراك اليوم إلى {value}")
    elif period == "week":
        SERVICE_COST_week = value
        bot.reply_to(message, f"تم تغيير سعر اشتراك الاسبوع إلى {value}")
    else:
        bot.reply_to(message, "الفترة غير معروفة. استخدم hour أو day أو week.")



@bot.message_handler(commands=["start"])
def start(message):
    user_id = str(message.from_user.id)
    data = read_data()
    
    
    if user_id not in data:
        mes = types.InlineKeyboardMarkup(row_width=1)
        buy = types.InlineKeyboardButton("Buy Vip", callback_data='Buy')
        mes.add(buy)
        name = message.from_user.first_name
        bot.send_photo(photo=photo_url,chat_id=message.chat.id, caption=f'''• Welcome Dear »{name} In Otp Checker Bot
- You Are Not Subscribed in BOT ❌

- For Subscribe in BOT Click Buy Vip
- Programmer ~ {owner_us}''', reply_markup=mes)
        return

    user_data = data[user_id]
    name = message.from_user.first_name
    
    if user_data['plan'] == 'vip':
        dev = types.InlineKeyboardMarkup(row_width=1)
        devv = types.InlineKeyboardButton("Developer", url=f'https://t.me/{owner_ln}')
        dev.add(devv)
        bot.send_photo(photo=photo_url,chat_id=message.chat.id, caption=f'''• Welcome Dear »{name} To OTP CHECKER
- You Are Subscribed in BOT 

- Expire - {user_data['timer']}

- Programmer ~ {owner_us}''',reply_markup=dev)

    else:
        mes = types.InlineKeyboardMarkup(row_width=1)
        buy = types.InlineKeyboardButton("Buy Vip", callback_data='Buy')
        mes.add(buy)
        bot.send_photo(photo=photo_url,chat_id=message.chat.id, caption=f'''• Welcome Dear »{name} In Otp Checker Bot
- You Are Not Subscribed in BOT ❌

- For Subscribe in BOT Click Buy Vip
- Programmer ~ {owner_us}''', reply_markup=mes)


@bot.callback_query_handler(func=lambda call: call.data == 'Buy')
def gates(call):
    markup = types.InlineKeyboardMarkup(row_width=1)
    gate_btn = types.InlineKeyboardButton("1 Hour", callback_data="buy_1hour")
    lock_btn = types.InlineKeyboardButton("1 Day", callback_data="buy_1day")
    unlock_btn = types.InlineKeyboardButton("1 Weak", callback_data="buy_1week")
    markup.add(gate_btn, lock_btn, unlock_btn)
    msg = f'''- Auto Pay ~ دفع تلقائي ✅
~ VIP Subscribe • VIPخطة الـ
- 1 Hour ~ {SERVICE_COST_hour} Stars🌟
- ساعة واحدة ~ {SERVICE_COST_hour} نجمة🌟
- 1 Day ~ {SERVICE_COST_day} Stars🌟
- يوم واحد - {SERVICE_COST_day} نجمة🌟
- 1 Week ~ {SERVICE_COST_week} Stars🌟
- اسبوع واحد ~ {SERVICE_COST_week} نجمة🌟

- Unlimited OTP Check 🔥
- فحص غير محدود لفترة انتهاء اشتراكك

- By ~ {owner_us}
'''
    bot.edit_message_caption(chat_id=call.message.chat.id, message_id=call.message.message_id, caption=msg, reply_markup=markup)
@bot.callback_query_handler(func=lambda call: call.data == 'buy_1hour')
def process_payment(call):
    
    prices = [
        LabeledPrice(label="اشتراك لمده ساعه", amount=SERVICE_COST_hour * 1)
    ]  

    bot.send_invoice(
        chat_id=call.message.chat.id,
        title="اشتراك لمده ساعه",
        description=f"ادفع {SERVICE_COST_hour} نجمة للاشتراك ساعه في البوت",
        provider_token="",
        currency="XTR",
        prices=prices,
        start_parameter="pay_with_stars",
        invoice_payload="Star-Payment-Payload",
    )


@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout_handler(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


@bot.message_handler(content_types=["successful_payment"])
def successful_payment(message):
    bot.send_message(message.chat.id, "تم الدفع بنجاح! شكرًا لاستخدامك الخدمة.")
    h=1
    with open('data.json', 'r') as json_file:
    	existing_data = json.load(json_file)
    	characters = string.ascii_uppercase + string.digits
    	pas =f'{owner_name}-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))
    	current_time = datetime.now()
    	ig = current_time + timedelta(hours=h)
    	plan='vip'
    	parts = str(ig).split(':')
    	ig = ':'.join(parts[:2])
    	with open('data.json', 'r') as json_file:
    		existing_data = json.load(json_file)
    		new_data = {
				pas : {
	  "plan": plan,
	  "time": ig,
			}
			}
    		existing_data.update(new_data)
    		with open('data.json', 'w') as json_file:
    			json.dump(existing_data, json_file, ensure_ascii=False, indent=4)	
    			msg=f'''<b>
Payment Done Sucssesfully

This The Code 
You Can Redeem It Or Send It gift for your frined 

├𝗦𝗧𝗔𝗧𝗨𝗦»»»{plan}
├𝗘𝘅𝗽𝗶𝗿𝗲𝘀 𝗼𝗻»»»{ig}
├『{owner_ln}』
├𝑲𝒆𝒚  <code>{pas}</code>	
├𝙐𝙨𝙖𝙜𝙚 /redeem [𝗞𝗘𝗬]
</b>'''
    			bot.send_message(message.chat.id,msg,parse_mode="HTML")


@bot.callback_query_handler(func=lambda call: call.data == 'buy_1day')
def process_payment(call):
    
    prices = [
        LabeledPrice(label="اشتراك لمده يوم", amount=SERVICE_COST_day * 1)
    ]  

    bot.send_invoice(
        chat_id=call.message.chat.id,
        title="اشتراك لمده يوم",
        description=f"ادفع {SERVICE_COST_day} نجمة للاشتراك يوم في البوت",
        provider_token="",
        currency="XTR",
        prices=prices,
        start_parameter="pay_with_stars",
        invoice_payload="Star-Payment-Payload",
    )


@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout_handler(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


@bot.message_handler(content_types=["successful_payment"])
def successful_payment(message):
    bot.send_message(message.chat.id, "تم الدفع بنجاح! شكرًا لاستخدامك الخدمة.")
    h=24
    with open('data.json', 'r') as json_file:
    	existing_data = json.load(json_file)
    	characters = string.ascii_uppercase + string.digits
    	pas =f'{owner_name}-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))
    	current_time = datetime.now()
    	ig = current_time + timedelta(hours=h)
    	plan='vip'
    	parts = str(ig).split(':')
    	ig = ':'.join(parts[:2])
    	with open('data.json', 'r') as json_file:
    		existing_data = json.load(json_file)
    		new_data = {
				pas : {
	  "plan": plan,
	  "time": ig,
			}
			}
    		existing_data.update(new_data)
    		with open('data.json', 'w') as json_file:
    			json.dump(existing_data, json_file, ensure_ascii=False, indent=4)	
    			msg=f'''<b>
Payment Done Sucssesfully

This The Code 
You Can Redeem It Or Send It gift for your frined 

├𝗦𝗧𝗔𝗧𝗨𝗦»»»{plan}
├𝗘𝘅𝗽𝗶𝗿𝗲𝘀 𝗼𝗻»»»{ig}
├『{owner_ln}』
├𝑲𝒆𝒚  <code>{pas}</code>	
├𝙐𝙨𝙖𝙜𝙚 /redeem [𝗞𝗘𝗬]
</b>'''
    			bot.send_message(message,msg,parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == 'buy_1week')
def process_payment(call):
    
    prices = [
        LabeledPrice(label="اشتراك لمده اسبوع", amount=SERVICE_COST_week * 1)
    ]  

    bot.send_invoice(
        chat_id=call.message.chat.id,
        title="اشتراك لمده اسبوع",
        description=f"ادفع {SERVICE_COST_week} نجمة للاشتراك اسبوع في البوت",
        provider_token="",
        currency="XTR",
        prices=prices,
        start_parameter="pay_with_stars",
        invoice_payload="Star-Payment-Payload",
    )


@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout_handler(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


@bot.message_handler(content_types=["successful_payment"])
def successful_payment(message):
    bot.send_message(message.chat.id, "تم الدفع بنجاح! شكرًا لاستخدامك الخدمة.")
    h=168
    with open('data.json', 'r') as json_file:
    	existing_data = json.load(json_file)
    	characters = string.ascii_uppercase + string.digits
    	pas =f'{owner_name}-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))
    	current_time = datetime.now()
    	ig = current_time + timedelta(hours=h)
    	plan='vip'
    	parts = str(ig).split(':')
    	ig = ':'.join(parts[:2])
    	with open('data.json', 'r') as json_file:
    		existing_data = json.load(json_file)
    		new_data = {
				pas : {
	  "plan": plan,
	  "time": ig,
			}
			}
    		existing_data.update(new_data)
    		with open('data.json', 'w') as json_file:
    			json.dump(existing_data, json_file, ensure_ascii=False, indent=4)	
    			msg=f'''<b>
Payment Done Sucssesfully

This The Code 
You Can Redeem It Or Send It gift for your frined 

├𝗦𝗧𝗔𝗧𝗨𝗦»»»{plan}
├𝗘𝘅𝗽𝗶𝗿𝗲𝘀 𝗼𝗻»»»{ig}
├『{owner_ln}』
├𝑲𝒆𝒚  <code>{pas}</code>	
├𝙐𝙨𝙖𝙜𝙚 /redeem [𝗞𝗘𝗬]
</b>'''
    			bot.send_message(message,msg,parse_mode="HTML")

@bot.message_handler(func=lambda message: message.text.lower().startswith('.redeem') or message.text.lower().startswith('/redeem'))
def respond_to_vbv(message):
    def my_function():
        global stop
        try:
            re = message.text.split(' ')[1]
            with open('data.json', 'r') as file:
                json_data = json.load(file)
            
            if re not in json_data:
                raise KeyError(f'Code {re} not found in JSON data.')
            
            timer = json_data[re]['time']
            typ = json_data[re]['plan']
            json_data[str(message.from_user.id)] = {'timer': timer, 'plan': typ}
            
            with open('data.json', 'w') as file:
                json.dump(json_data, file, indent=2)
            
            with open('data.json', 'r') as json_file:
                data = json.load(json_file)
            
            del data[re]
            
            with open('data.json', 'w') as json_file:
                json.dump(data, json_file, ensure_ascii=False, indent=4)
            
            msg = f'''<b>𓆩𝗞𝗲𝘆 𝗥𝗲𝗱𝗲𝗲𝗺𝗲𝗱 𝗦𝘂𝗰𝗰𝗲𝘀𝘀𝗳𝘂𝗹𝗹𝘆𓆪! 👑🌪:  𝐃ev : 『{owner_us}』  »»{timer}
{typ}</b>'''
            bot.reply_to(message, msg, parse_mode="HTML")
        except KeyError as e:
            print('ERROR : ', e)
            bot.reply_to(message, '<b>Incorrect code or it has already been redeemed </b>', parse_mode="HTML")
        except Exception as e:
            print('ERROR : ', e)
            bot.reply_to(message, '<b>An error occurred while processing your request.</b>', parse_mode="HTML")
    
    my_thread = threading.Thread(target=my_function)
    my_thread.start()

@bot.message_handler(commands=["code"])
def code(message):
	def my_function():
		id=message.from_user.id
		if not id ==admin:
			return
		try:
			h=float(message.text.split(' ')[1])
			with open('data.json', 'r') as json_file:
				existing_data = json.load(json_file)
			characters = string.ascii_uppercase + string.digits
			pas =f'{owner_name}-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))+'-'+''.join(random.choices(characters, k=4))
			current_time = datetime.now()
			ig = current_time + timedelta(hours=h)
			plan='vip'
			parts = str(ig).split(':')
			ig = ':'.join(parts[:2])
			with open('data.json', 'r') as json_file:
				existing_data = json.load(json_file)
			new_data = {
				pas : {
	  "plan": plan,
	  "time": ig,
			}
			}
			existing_data.update(new_data)
			with open('data.json', 'w') as json_file:
				json.dump(existing_data, json_file, ensure_ascii=False, indent=4)	
			msg=f'''<b>
🕸𓆩𝐊𝐞𝐲 𝐂𝐫𝐞𝐚𝐭𝐞𝐝𓆪
🕷🕸🕷🕸🕷🕸🕷🕸🕷🕸                     
├𝗦𝗧𝗔𝗧𝗨𝗦»»»{plan}
├𝗘𝘅𝗽𝗶𝗿𝗲𝘀 𝗼𝗻»»»{ig}
├『{owner_ln}』
├𝑲𝒆𝒚  <code>{pas}</code>	
├𝙐𝙨𝙖𝙜𝙚 /redeem 🕷[𝗞𝗘𝗬]
</b>'''
			bot.reply_to(message,msg,parse_mode="HTML")
			
			

		except Exception as e:
			print('ERROR : ',e)
			bot.reply_to(message,e,parse_mode="HTML")
	my_thread = threading.Thread(target=my_function)
	my_thread.start()


@bot.message_handler(func=lambda message: message.text.lower().startswith('.vbv') or message.text.lower().startswith('/vbv'))
def respond_to_vbv(message):
	 functions = [name for name, obj in inspect.getmembers(vbv, inspect.isfunction)]
	 print(functions)
	 g= (random.choice(functions))
	 gate='3D Lookup'
	 name = message.from_user.first_name
	 idt=message.from_user.id
	 id=message.chat.id
	 try:command_usage[idt]['last_time']
	 except:command_usage[idt] = {
	    'last_time': datetime.now()
	   }
	 if command_usage[idt]['last_time'] is not None:
	  current_time = datetime.now()
	  time_diff = (current_time - command_usage[idt]['last_time']).seconds
	  if time_diff < 6:
	   bot.reply_to(message, f"<b>Try again after {6-time_diff} seconds.</b>",parse_mode="HTML")
	   return 
	 ko = (bot.reply_to(message, "𝘾𝙝𝙚𝙘𝙠𝙞𝙣𝙜 𝙔𝙤𝙪𝙧 𝘾𝙖𝙧𝙙𝙨...⌛").message_id)
	 try:
	  cc = message.reply_to_message.text
	 except:
	  cc=message.text
	 cc=str(reg(cc))
	 if cc == 'None':
	  bot.edit_message_text(chat_id=message.chat.id, message_id=ko, text='''<b>🚫 Oops!
	Please ensure you enter the card details in the correct format:غلطططط
	Card: XXXXXXXXXXXXXXXX|MM|YYYY|CVV</b>''',parse_mode="HTML")
	  return
	 start_time = time.time()
	 try:
	  command_usage[idt]['last_time'] = datetime.now()
	  last = str(getattr(vbv, g)(cc))
	 except Exception as e:
	  last='Error'
	 try: data = requests.get('https://bins.antipublic.cc/bins/'+cc[:6]).json()
	 except: pass
	 try:
	  brand = data['brand']
	 except:
	  brand = 'Unknown'
	 try:
	  card_type = data['type']
	 except:
	  card_type = 'Unknown'
	 try:
	  country = data['country_name']
	  country_flag = data['country_flag']
	 except:
	  country = 'Unknown'
	  country_flag = 'Unknown'
	 try:
	  bank = data['bank']
	 except:
	  bank = 'Unknown'
	 end_time = time.time()
	 execution_time = end_time - start_time
	 msg=f'''<b>𝗣𝗔𝗦𝗦𝗘𝗗  ✅ 
	
[❖] 𝗖𝗖 ⇾<code>{cc}</code>
[❖] 𝗚𝗔𝗧𝗘𝗦 ⇾ {gate}
[❖] 𝗥𝗘𝗦𝗣𝗢𝗡𝗦𝗘 →{last}
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗜𝗡 → <code>{cc[:6]} - {card_type} - {brand}</code>
[❖] 𝗕𝗮𝗻𝗸  → {bank}
[❖] 𝗖𝗼𝘂𝗻𝘁𝗿𝘆 → <code>{country} - {country_flag}</code> 
━━━━━━━━━━━━━━━━
[❖] 𝗣𝗿𝗼𝘅𝘆 ⇾ 𝗟𝗶𝘃𝗲 [1XX.XX.XX 🟢]
[❖] 𝗧𝗶𝗺𝗲 𝗧𝗮𝗸𝗲𝗻 ⇾{"{:.1f}".format(execution_time)} secounds .
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗼𝘁 𝗕𝘆 ⇾ 『{owner_us}』</b>'''
	 msgd=f'''<b>𝗥𝗘𝗝𝗘𝗖𝗧𝗘𝗗 ❌
	
[❖] 𝗖𝗖 ⇾<code>{cc}</code>
[❖] 𝗚𝗔𝗧𝗘𝗦 ⇾ {gate}
[❖] 𝗥𝗘𝗦𝗣𝗢𝗡𝗦𝗘 →{last}
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗜𝗡 → <code>{cc[:6]} - {card_type} - {brand}</code>
[❖] 𝗕𝗮𝗻𝗸  → {bank}
[❖] 𝗖𝗼𝘂𝗻𝘁𝗿𝘆 → <code>{country} - {country_flag}</code> 
━━━━━━━━━━━━━━━━
[❖] 𝗣𝗿𝗼𝘅𝘆 ⇾ 𝗟𝗶𝘃𝗲 [1XX.XX.XX 🟢]
[❖] 𝗧𝗶𝗺𝗲 𝗧𝗮𝗸𝗲𝗻 ⇾{"{:.1f}".format(execution_time)} secounds .
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗼𝘁 𝗕𝘆 ⇾ 『{owner_us}』</b>'''
	 if 'Authenticate Attempt Successful' in last or 'Authenticate Successful' in last or 'authenticate_successful' in last:
		 bot.edit_message_text(chat_id=message.chat.id, message_id=ko, text= msgd)
@bot.callback_query_handler(func=lambda call: call.data == 'stop')
def stop_callback(call):
    id = call.from_user.id
    stopuser[f'{id}']['status'] = 'stop'
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f'𝗦𝗧𝗢𝗣𝗣𝗘𝗗 ✅\n𝑩𝑶𝑻 𝑩𝒀 ➜『{owner_us}』')

@bot.message_handler(func=lambda message: message.text.lower().startswith('.mvbv') or message.text.lower().startswith('/mvbv'))
def respond_to_mvbv(message):
    gate = '3D Lookup'
    name = message.from_user.first_name
    idt = message.from_user.id
    id = message.chat.id
    try:
        command_usage[idt]['last_time']
    except:
        command_usage[idt] = {
            'last_time': datetime.now()
        }
    if command_usage[idt]['last_time'] is not None:
        current_time = datetime.now()
        time_diff = (current_time - command_usage[idt]['last_time']).seconds
        if time_diff < 20:
            bot.reply_to(message, f"<b>Try again after {20 - time_diff} seconds.</b>", parse_mode="HTML")
            return

    ko = bot.reply_to(message, "𝘾𝙝𝙚𝙘𝙠𝙞𝙣𝙜 𝙔𝙤𝙪𝙧 𝘾𝙖𝙧𝙙𝙨...⌛").message_id

    try:
        cc = message.reply_to_message.text
    except:
        cc = message.text

    
    cc_list = cc.split()  
    if len(cc_list) > 5:
        cc_list = cc_list[:5]  

    results = []
    for card in cc_list:
        functions = [name for name, obj in inspect.getmembers(vbv, inspect.isfunction)]
        print(functions)
        g = (random.choice(functions))
        
        card = card.strip()
        card = str(reg(card))


        start_time = time.time()
        try:
            command_usage[idt]['last_time'] = datetime.now()
            last = str(getattr(vbv, g)(cc))
        except Exception as e:
            last = 'Error'

        try:
            data = requests.get(f'https://bins.antipublic.cc/bins/{card[:6]}').json()
        except:
            data = {}

        brand = data.get('brand', 'Unknown')
        card_type = data.get('type', 'Unknown')
        country = data.get('country_name', 'Unknown')
        country_flag = data.get('country_flag', 'Unknown')
        bank = data.get('bank', 'Unknown')

        end_time = time.time()
        execution_time = end_time - start_time

        msg = f'''<b>𝗣𝗔𝗦𝗦𝗘𝗗  ✅ 
[❖] 𝗖𝗖 ⇾<code>{card}</code>
[❖] 𝗚𝗔𝗧𝗘𝗦 ⇾ {gate}
[❖] 𝗥𝗘𝗦𝗣𝗢𝗡𝗦𝗘 →{last}
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗜𝗡 → <code>{card[:6]} - {card_type} - {brand}</code>
[❖] 𝗕𝗮𝗻𝗸  → {bank}
[❖] 𝗖𝗼𝘂𝗻𝘁𝗿𝘆 → <code>{country} - {country_flag}</code> 
━━━━━━━━━━━━━━━━
[❖] 𝗣𝗿𝗼𝘇𝘆 ⇾ 𝗟𝗶𝘃𝗲 [1XX.XX.XX 🟢]
[❖] 𝗧𝗶𝗺𝗲 𝗧𝗮𝗸𝗲𝗻 ⇾{"{:.1f}".format(execution_time)} secounds .
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗼𝘁 𝗕𝘆 ⇾ 『{owner_us}』</b>'''

        msgd = f'''<b>𝗥𝗘𝗝𝗘𝗖𝗧𝗘𝗗 ❌
[❖] 𝗖𝗖 ⇾<code>{card}</code>
[❖] 𝗚𝗔𝗧𝗘𝗦 ⇾ {gate}
[❖] 𝗥𝗘𝗦𝗣𝗢𝗡𝗦𝗘 →{last}
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗜𝗡 → <code>{card[:6]} - {card_type} - {brand}</code>
[❖] 𝗕𝗮𝗻𝗸  → {bank}
[❖] 𝗖𝗼𝘂𝗻𝘁𝗿𝘆 → <code>{country} - {country_flag}</code> 
━━━━━━━━━━━━━━━━
[❖] 𝗣𝗿𝗼𝘇𝘆 ⇾ 𝗟𝗶𝘃𝗲 [1XX.XX.XX 🟢]
[❖] 𝗧𝗶𝗺𝗲 𝗧𝗮𝗸𝗲𝗻 ⇾{"{:.1f}".format(execution_time)} secounds .
━━━━━━━━━━━━━━━━
[❖] 𝗕𝗼𝘁 𝗕𝘆 ⇾ 『{owner_us}』</b>'''

        if 'Authenticate Attempt Successful' in last or 'Authenticate Successful' in last or 'authenticate_successful' in last:
            results.append(msg)
        else:
            results.append(msgd)
        
        final_message = "𝘾𝙝𝙚𝙘𝙠𝙞𝙣𝙜 𝙔𝙤𝙪𝙧 𝘾𝙖𝙧𝙙𝙨...⌛\n\n" + "\n\n".join(results)
        bot.edit_message_text(final_message, chat_id=id, message_id=ko, parse_mode="HTML")



@bot.message_handler(content_types=["document"])
def main(message):
		name = message.from_user.first_name
		with open('data.json', 'r') as file:
			json_data = json.load(file)
		id=message.from_user.id
		
		try:BL=(json_data[str(id)]['plan'])
		except:
			BL='𝗙𝗥𝗘𝗘'
		if BL == '𝗙𝗥𝗘𝗘':
			with open('data.json', 'r') as json_file:
				existing_data = json.load(json_file)
			new_data = {
				id : {
	  "plan": "𝗙𝗥𝗘𝗘",
	  "timer": "none",
				}
			}
	
			existing_data.update(new_data)
			with open('data.json', 'w') as json_file:
				json.dump(existing_data, json_file, ensure_ascii=False, indent=4)	
			keyboard = types.InlineKeyboardMarkup()
			contact_button = types.InlineKeyboardButton(text="✨ 𝗢𝗪𝗡𝗘𝗥  ✨", url=f"https://t.me/{owner_ln}")
			keyboard.add(contact_button)
			bot.send_message(chat_id=message.chat.id, text=f'''<b>𝑯𝑬𝑳𝑳𝑶 {name}
خطة الVIP تتيح لك استخدام كل الادوات والبوابات في البوت بلا حدود 
يمكنك ايضا فحص البطاقات من خلال ملف 
━━━━━━━━━━━━━━━━━
اسعار الاشتراك في خطة الVIP: 
يوم = 1$
3 ايام = 2$
اسبوع = 6.5$ 
شهر = 15$
----------------------------------
طرق الدفع :-
UTSD 
TON 
يورزات ثلاثي 
اسيا سيل اضرب مبلغ مرتين 2
━━━━━━━━━━━━━━━━━
Owner 
『{owner_us}』</b>
''',reply_markup=keyboard)
			return
		with open('data.json', 'r') as file:
			json_data = json.load(file)
			date_str=json_data[str(id)]['timer'].split('.')[0]
		try:
			provided_time = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
		except Exception as e:
			keyboard = types.InlineKeyboardMarkup()
			contact_button = types.InlineKeyboardButton(text="✨ 𝗢𝗪𝗡𝗘𝗥  ✨", url=f"https://t.me/{owner_ln}")
			keyboard.add(contact_button)
			bot.send_message(chat_id=message.chat.id, text=f'''<b>𝑯𝑬𝑳𝑳𝑶 {name}
خطة الVIP تتيح لك استخدام كل الادوات والبوابات في البوت بلا حدود 
يمكنك ايضا فحص البطاقات من خلال ملف 
━━━━━━━━━━━━━━━━━
اسعار الاشتراك في خطة الVIP: 
يوم = 1$
3 ايام = 2$
اسبوع = 6.5$ 
شهر = 15$
----------------------------------
طرق الدفع :-
UTSD 
TON 
يورزات ثلاثي 
اسيا سيل اضرب مبلغ مرتين 2
━━━━━━━━━━━━━━━━━
Owner 
『{owner_us}』</b>
''',reply_markup=keyboard)
			return
		current_time = datetime.now()
		required_duration = timedelta(hours=0)
		if current_time - provided_time > required_duration:
			keyboard = types.InlineKeyboardMarkup()
			contact_button = types.InlineKeyboardButton(text="✨ 𝗢𝗪𝗡𝗘𝗥  ✨", url=f"https://t.me/{owner_ln}")
			keyboard.add(contact_button)
			bot.send_message(chat_id=message.chat.id, text=f'''<b>𝙔𝙤𝙪 𝘾𝙖𝙣𝙣𝙤𝙩 𝙐𝙨𝙚 𝙏𝙝𝙚 𝘽𝙤𝙩 𝘽𝙚𝙘𝙖𝙪𝙨𝙚 𝙔𝙤𝙪𝙧 𝙎𝙪𝙗𝙨𝙘𝙧𝙞𝙥𝙩𝙞𝙤𝙣 𝙃𝙖𝙨 𝙀𝙭𝙥𝙞𝙧𝙚𝙙</b>
		''',reply_markup=keyboard)
			with open('data.json', 'r') as file:
				json_data = json.load(file)
			json_data[str(id)]['timer'] = 'none'
			json_data[str(id)]['paln'] = '𝗙𝗥𝗘𝗘'
			with open('data.json', 'w') as file:
				json.dump(json_data, file, indent=2)
			return
		keyboard = types.InlineKeyboardMarkup()
		ds = types.InlineKeyboardButton(text=f" 3DS GATE ☄ ",callback_data='dsg')
		keyboard.add(ds)
		bot.reply_to(message, text=f'𝘾𝙝𝙤𝙤𝙨𝙚 𝙏𝙝𝙚 𝙂𝙖𝙩𝙚𝙬𝙖𝙮 𝙔𝙤𝙪 𝙒𝙖𝙣𝙩 𝙏𝙤 𝙐𝙨𝙚',reply_markup=keyboard)
		ee = bot.download_file(bot.get_file(message.document.file_id).file_path)
		with open("combo.txt", "wb") as w:
			w.write(ee)
def notify_owner(gate):
    bot.send_message(admin, f"يجب تحديث البوابة: {gate} بسبب حدوث خطأ.")


@bot.message_handler(commands=['admin'])
def admin_menu(message):
    id = message.chat.id
    if id == admin:
    	
    	markup = types.InlineKeyboardMarkup(row_width=1)
    	times = types.InlineKeyboardButton("Time Sleep", callback_data='times')
    	gates_btn = types.InlineKeyboardButton("Gates", callback_data='gates')
    	gate_btn = types.InlineKeyboardButton("Gates Update", callback_data='gates_files')
    	cmds_btn = types.InlineKeyboardButton("Admin Cmds", callback_data='admin_cmd')
    	markup.add(times, gates_btn, gate_btn,cmds_btn)
    	bot.send_message(message.chat.id, "Choose", reply_markup=markup)
    else:
    	bot.send_message(message.chat.id, "انت مش المالك يحب")
    	
@bot.callback_query_handler(func=lambda call: call.data == 'admin_cmd')
def gates(call):
    ad_cmd = '''
    Here is Your Admin Cmds
    •/set_name (name) - To change Owner name on bot
    
    •/set_user (user) - To change owner user on bot
    
    •/set_price (hour,day,week) (price) - to change vip price
    
    /set_alerts (True,False) - To Change Gate Alerts(will be load because any unknown error will send message to you)
    '''
    bot.edit_message_text(
        text=ad_cmd,
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
 
    )
    
@bot.callback_query_handler(func=lambda call: call.data == 'times')
def gates(call):
    markup = types.InlineKeyboardMarkup(row_width=1)
    lookup_btn = types.InlineKeyboardButton("3D Lookup", callback_data='time_sleep:3D Lookup')
    
    markup.add(lookup_btn)
    
    
    bot.edit_message_text(
        text="اختر البوابة لتغيير مدة التايم سليب أو إدارة البوابات:",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('time_sleep:'))
def time_sleep_menu(call):
    gate = call.data.split(':')[1]
    markup = types.InlineKeyboardMarkup(row_width=1)
    current_time_sleep = types.InlineKeyboardButton(f"Time Sleep now: {time_sleeps[gate]}", callback_data='none')
    change_time_sleep = types.InlineKeyboardButton("Change Time Sleep", callback_data=f'change_time_sleep:{gate}')
    markup.add(current_time_sleep, change_time_sleep)
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"بوابة {gate}", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('change_time_sleep:'))
def ask_for_new_time_sleep(call):
    gate = call.data.split(':')[1]
    msg = bot.send_message(call.message.chat.id, f"أرسل مدة التايم سليب الجديدة لـ {gate} (بالثواني):")
    bot.register_next_step_handler(msg, set_new_time_sleep, gate)

def set_new_time_sleep(message, gate):
    try:
        new_time_sleep = int(message.text)
        time_sleeps[gate] = new_time_sleep
        bot.send_message(message.chat.id, f"تم تغيير مدة التايم سليب لـ {gate} إلى {new_time_sleep} ثانية.")
    except ValueError:
        bot.send_message(message.chat.id, "الرجاء إرسال رقم صحيح.")


@bot.callback_query_handler(func=lambda call: call.data == 'gates')
def gates(call):
    markup = types.InlineKeyboardMarkup(row_width=1)
    for gate, status in gate_status.items():
        gate_btn = types.InlineKeyboardButton(f"{gate} - {status}", callback_data=f"{gate}_status")
        lock_btn = types.InlineKeyboardButton("قفل", callback_data=f"{gate}_lock")
        unlock_btn = types.InlineKeyboardButton("فتح", callback_data=f"{gate}_unlock")
        markup.add(gate_btn, lock_btn, unlock_btn)
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text="اختر بوابة لإدارة:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: any(call.data.endswith(action) for action in ['_lock', '_unlock', '_status']))
def handle_gate(call):
    gate_action = call.data.split('_')
    gate = gate_action[0]
    action = gate_action[1]
    
    if action == 'lock':
        gate_status[gate] = 'closed'
    elif action == 'unlock':
        gate_status[gate] = 'open'
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for gate, status in gate_status.items():
        gate_btn = types.InlineKeyboardButton(f"{gate} - {status}", callback_data=f"{gate}_status")
        lock_btn = types.InlineKeyboardButton("قفل", callback_data=f"{gate}_lock")
        unlock_btn = types.InlineKeyboardButton("فتح", callback_data=f"{gate}_unlock")
        markup.add(gate_btn, lock_btn, unlock_btn)
    
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text="اختر بوابة لإدارة:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data == 'gates_files')
def gates_files_menu(call):
    markup = types.InlineKeyboardMarkup(row_width=1)
    lookup_btn = types.InlineKeyboardButton("3D Lookup", callback_data='change_gate:3D Lookup')
    markup.add(lookup_btn)
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, 
                          text="اختر البوابة لتغيير الملف:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('change_gate:'))
def change_gate_menu(call):
    gate = call.data.split(':')[1]
    markup = types.InlineKeyboardMarkup(row_width=1)
    change_gate_btn = types.InlineKeyboardButton("اضافه بوابه", callback_data=f'upload_gate:{gate}') 
    delet = types.InlineKeyboardButton("🗑 حذف بوابة", callback_data="delete_gate")
    markup.add(change_gate_btn,delet)
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, 
                          text=f"الآن اختر {gate} لتغيير الملف:", reply_markup=markup)

import importlib.util
import inspect
def load_vbv():
    spec = importlib.util.spec_from_file_location("vbv", "vbv.py")
    vbv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vbv)
    return vbv
def get_functions():
    vbv = load_vbv()
    return [name for name, obj in inspect.getmembers(vbv, inspect.isfunction)]



@bot.callback_query_handler(func=lambda call: call.data == "delete_gate")
def show_delete_menu(call):
    functions = get_functions()
    
    if not functions:
        bot.send_message(call.message.chat.id, "❌ لا توجد دوال لحذفها.")
        return

    keyboard = telebot.types.InlineKeyboardMarkup()
    for func in functions:
        keyboard.add(telebot.types.InlineKeyboardButton(func, callback_data=f"confirm_delete:{func}"))

    bot.send_message(call.message.chat.id, "🔻 اختر الدالة التي تريد حذفها:", reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_delete:'))
def delete_gate(call):
    function_name = call.data.split(":")[1]
    
    try:
        file_path = "vbv.py"
       
        with open(file_path, "r", encoding="utf-8") as file:
            lines = file.readlines()
        
        
        pattern = re.compile(r'^def\s+' + re.escape(function_name) + r'\s*\(')
        
        new_lines = []
        inside_function = False

        for line in lines:
            
            if pattern.match(line):
                inside_function = True
                continue

            elif inside_function and line.strip().startswith("def "):
                inside_function = False
            
            if not inside_function:
                new_lines.append(line)
        
        
        with open(file_path, "w", encoding="utf-8") as file:
            file.writelines(new_lines)
        
        bot.send_message(call.message.chat.id, f"✅ تم حذف الدالة `{function_name}` بنجاح.", parse_mode="Markdown")
    
    except Exception as e:
        bot.send_message(call.message.chat.id, f"❌ حدث خطأ أثناء الحذف: {e}")


@bot.callback_query_handler(func=lambda call: call.data.startswith('upload_gate:'))
def upload_gate_file(call):
    gate = call.data.split(':')[1]
    bot.send_message(call.message.chat.id, f"أرسل ملف البوابة الجديدة لـ {gate}.")
    bot.register_next_step_handler(call.message, handle_gate_file, gate)

def handle_gate_file(message, gate):
    try:
        if message.document:
            file_id = message.document.file_id
            file_info = bot.get_file(file_id)
            file_name = message.document.file_name

            
            if gate == '3D Lookup':
                file_path = 'vbv.py'


            new_file_content = bot.download_file(file_info.file_path).decode('utf-8')

            
            with open(file_path, 'r', encoding='utf-8') as existing_file:
                old_content = existing_file.read()


            updated_content = old_content + "\n\n" + new_file_content


            with open(file_path, 'w', encoding='utf-8') as updated_file:
                updated_file.write(updated_content)

            bot.send_message(message.chat.id, f"تمت إضافة البوابه إلى {file_path} بنجاح.")
        else:
            bot.send_message(message.chat.id, "الرجاء إرسال ملف البوابة.")
    except Exception as e:
        bot.send_message(message.chat.id, f"حدث خطأ أثناء تغيير الملف: {e}")
@bot.callback_query_handler(func=lambda call: any(call.data.endswith(action) for action in ['_lock', '_unlock', '_status']))
def handle_gate(call):
    gate_action = call.data.split('_')
    gate = gate_action[0]
    action = gate_action[1]
    
    if action == 'lock':
        gate_status[gate] = 'closed'
    elif action == 'unlock':
        gate_status[gate] = 'open'
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for gate, status in gate_status.items():
        gate_btn = types.InlineKeyboardButton(f"{gate} - {status}", callback_data=f"{gate}_status")
        lock_btn = types.InlineKeyboardButton("قفل", callback_data=f"{gate}_lock")
        unlock_btn = types.InlineKeyboardButton("فتح", callback_data=f"{gate}_unlock")
        markup.add(gate_btn, lock_btn, unlock_btn)
    
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text="اختر بوابة لإدارة:", reply_markup=markup)


def check_gate(gate):
    if gate_status.get(gate) == 'closed':
        return False
    return True


@bot.callback_query_handler(func=lambda call: call.data == 'dsg')
def dsg_gate(call):
    
    gate = '3D Lookup'
    if not check_gate(gate):
        bot.send_message(call.message.chat.id, f"البوابة {gate} تحت الصيانة.")
        return

    def my_function():
        id = call.from_user.id
        otp = nonotp = 0

        if f'{id}' not in stopuser:
        	stopuser[f'{id}'] = {'status': 'start'}
        else:
        	stopuser[f'{id}']['status'] = 'start'
      

        ko = bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text="𝘾𝙝𝙚𝙘𝙠𝙞𝙣𝙜 𝙔𝙤𝙪𝙧 𝘾𝙖𝙧𝙙𝙨...⌛")
        try:
            with open("combo.txt", 'r') as file:
                lino = file.readlines()
                total = len(lino)
                for cc in lino:
                    functions = [name for name, obj in inspect.getmembers(vbv, inspect.isfunction)]
                    print(functions)
                    g = (random.choice(functions))

                    if stopuser[f'{id}']['status'] == 'stop':
   
                        bot.edit_message_text(chat_id=call.message.chat.id, message_id=ko.message_id, text=f'𝗦𝗧𝗢𝗣𝗣𝗘𝗗 ✅\n𝑩𝑶𝑻 𝑩𝒀 ➜『{owner_us}』')
                        return

                    try:
                        data = requests.get('https://lookup.binlist.net/'+cc[:6]).json()
                    except:
                        pass

                    
                    try:
                        bank = data['bank']['name']
                    except:
                        bank = '𝒖𝒏𝒌𝒏𝒐𝒘𝒏'
                    try:
                        country_flag = data['country']['emoji']
                    except:
                        country_flag = '𝒖𝒏𝒌𝒏𝒐𝒘𝒏'
                    try:
                        country = data['country']['name']
                    except:
                        country = '𝒖𝒏𝒌𝒏𝒐𝒘𝒏'
                    try:
                        brand = data['scheme']
                    except:
                        brand = '𝒖𝒏𝒌𝒏𝒐𝒘𝒏'
                    try:
                        card_type = data['type']
                    except:
                        card_type = '𝒖𝒏𝒌𝒏𝒐𝒘𝒏'
                    try:
                        url = data['bank']['url']
                    except:
                        url = '𝒖𝒏𝒌𝒏𝒐𝒘𝒏'

                    start_time = time.time()
                    try:
                        last = str(getattr(vbv, g)(cc))
                    except Exception as e:
                        if alerts:
                        	notify_owner(g)
                      
                        print(e)
                        last = "ERROR"
                    if '3DS Challenge Required ❌' in last:
                        last = '3DS Challenge Required ❌'
                    elif 'authenticate_successful' in last:
                        last = 'Authenticate Successful'

                    
                    mes = types.InlineKeyboardMarkup(row_width=1)
                    cm1 = types.InlineKeyboardButton(f"• {cc} •", callback_data='u8')
                    g = types.InlineKeyboardButton(f"• {g} •", callback_data='u8')
                    status = types.InlineKeyboardButton(f"• 𝙎𝙏𝘼𝙏𝙐𝙎 👽 ➜ {last} •", callback_data='u8')
                    cm3 = types.InlineKeyboardButton(f"• OTP ✅ ➜ [ {otp} ] •", callback_data='x')
                    risk = types.InlineKeyboardButton(f"• NON OTP 🕸➜ [ {nonotp} ] •", callback_data='x')
                    cm5 = types.InlineKeyboardButton(f"• 𝙏𝙊𝙏𝘼𝙇 🌪➜ [ {total} ] •", callback_data='x')
                    stop = types.InlineKeyboardButton(f"[ 𝙎𝙏𝗢𝙋 ]", callback_data='stop')
                    mes.add(cm1,g,status, cm3, risk, cm5, stop)

                    end_time = time.time()
                    execution_time = end_time - start_time

                    
                    bot.edit_message_text(chat_id=call.message.chat.id,
                                          message_id=call.message.message_id,
                                          text=f'''𝙋𝙡𝙚𝙖𝙨𝙚 𝙒𝙖𝙞𝙩 𝙒𝙝𝙞𝙡𝙚 𝙔𝙤𝙪𝙧 𝘾𝙖𝙧𝙙𝙨 𝘼𝙧𝙚 𝘽𝙚𝙞𝙣𝙜 𝘾𝙝𝙚𝙘𝙠 𝘼𝙩 𝙏𝙝𝙚 𝙂𝙖𝙩𝙚𝙬𝙖𝙮 {gate}
                                          𝘽𝙤𝙩 𝘽𝙮『{owner_us}』''', reply_markup=mes)

                    
                    msg = f'''<b> 
OTP ✅
[❖] 𝗖𝗖 ⇾<code>{cc}</code>
[❖] 𝗚𝗔𝗧𝗘𝗦 ⇾ {gate}
[❖] 𝗥𝗘𝗦𝗣𝗢𝗡𝗦𝗘 →{last}
 ━━━━━━━━━━━━━━
 [❖] 𝗕𝗜𝗡 → <code>{cc[:6]} - {card_type} - {brand}</code>
[❖] 𝗕𝗮𝗻𝗸  → {bank}
 [❖] 𝗖𝗼𝘂𝗻𝘁𝗿𝘆 → <code>{country} - {country_flag}</code>
━━━━━━━━━━━━━━
Pяσχу -> [ ℓινє [1XX.XX.XX 🟢] ]
 [❖] 𝗧𝗶𝗺𝗲 𝗧𝗮𝗸𝗲𝗻 ⇾{"{:.1f}".format(execution_time)} secounds .
                    ━━━━━━━━━━━━━━
 𝗕𝗼𝘁 𝗕𝘆 ⇾『{owner_us}』</b>'''
                    if '3DS Challenge Required ❌' in last or 'challenge_required'  in last or '3DS Challenge Required' in last:
                        otp += 1
                        bot.send_message(call.from_user.id, msg)
                        
                    elif 'Unknown Error ⚠️' in last and alerts:
                    	notify_owner(g)
                    	
                    else:
                        nonotp += 1
                        
                    time.sleep(4)
        except Exception as e:
            print(e)
            
    my_thread = threading.Thread(target=my_function)
    my_thread.start()




@bot.message_handler(commands=['gen'])
def generate_card(message):
    

        chat_id = message.chat.id
        try:
            initial_message = bot.reply_to(message, "Generating Started...⏳")
            card_info = message.text.split('/gen ', 1)[1]

            def multi_explode(delimiters, string):
                pattern = '|'.join(map(re.escape, delimiters))
                return re.split(pattern, string)

            split_values = multi_explode([":", "|", "⋙", " ", "/"], card_info)
            bin_value = ""
            mes_value = ""
            ano_value = ""
            cvv_value = ""
            
            if len(split_values) >= 1:
                bin_value = re.sub(r'[^0-9]', '', split_values[0])
            if len(split_values) >= 2:
                mes_value = re.sub(r'[^0-9]', '', split_values[1])
            if len(split_values) >= 3:
                ano_value = re.sub(r'[^0-9]', '', split_values[2])
            if len(split_values) >= 4:
                cvv_value = re.sub(r'[^0-9]', '', split_values[3])
                
            cards_data = ""
            f = 0
            while f < 10:
                card_number, exp_m, exp_y, cvv = gen_card(bin_value, mes_value, ano_value, cvv_value)
                cards_data += f"<code>{card_number}|{exp_m}|{exp_y}|{cvv}\n</code>"
                f += 1

            
            bin_info = process_bin_info(bin_value)

            
            msg = f"""
𝗕𝗜𝗡 ⇾ {bin_value}
𝗔𝗺𝗼𝘂𝗻𝘁 ⇾ 10

{cards_data}

𝗜𝗻𝗳𝗼: {bin_info['brand']} - {bin_info['card_type']} - {bin_info['card_level']}
𝐈𝐬𝐬𝐮𝐞𝐫: {bin_info['bank']}
𝗖𝗼𝘂𝗻𝘁𝗿𝘆: {bin_info['country_name']} {bin_info['flag']}
"""
            bot.edit_message_text(chat_id=chat_id, message_id=initial_message.message_id, text=msg, parse_mode='HTML')
        except Exception as e:
            bot.edit_message_text(chat_id=chat_id, message_id=initial_message.message_id, text=f"An error occurred: {e}")
    
	  
@bot.message_handler(commands=['bin'])
def process_bin(message):
    with open('data.json') as f:
	   	data = json.load(f)
	   	user_id = str(message.from_user.id)
	   	
    try:
        kg=bot.reply_to(message,f'<strong>[~] Processing Your request... </strong>',parse_mode="HTML")
        time.sleep(1)
        if '.bin' in message.text:
            P = message.text.split('.bin')[1].strip()
        elif '/bin' in message.text:
            P = message.text.split('/bin')[1].strip()

        start_time = time.time()

        meet_headers = {
            'Referer': 'https://bincheck.io/ar',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Mobile Safari/537.36',
        }

        response = requests.get(f'https://bincheck.io/ar/details/{P[:6]}', headers=meet_headers)
        soup = BeautifulSoup(response.text, 'html.parser')

        table1 = soup.find('table', class_='w-full table-auto')
        rows1 = table1.find_all('tr')

        table2 = soup.find_all('table', class_='w-full table-auto')[1]
        rows2 = table2.find_all('tr')

        for row in rows1:
            cells = row.find_all('td')
            if len(cells) == 2:
                cell1_text = cells[0].text.strip()
                cell2_text = cells[1].text.strip()
                if cell1_text == 'BIN/IIN':
                    bin_ = cell2_text
                elif cell1_text == 'العلامة التجارية للبطاقة':
                    brand = cell2_text
                elif cell1_text == 'نوع البطاقة':
                    card_type = cell2_text
                elif cell1_text == 'تصنيف البطاقة':
                    card_level = cell2_text
                elif cell1_text == 'اسم المصدر / البنك':
                    bank = cell2_text
                elif cell1_text == 'المُصدِر / هاتف البنك':
                    bank_phone = cell2_text

        for row in rows2:
            cells = row.find_all('td')
            if len(cells) == 2:
                cell1_text = cells[0].text.strip()
                cell2_text = cells[1].text.strip()
                if cell1_text == 'اسم الدولة ISO':
                    country_name = cells[1].text.strip()
                elif cell1_text == 'رمز البلد ISO A2':
                    country_iso_a2 = cell2_text
                elif cell1_text == 'ISO كود الدولة A3':
                    country_iso_a3 = cell2_text
                elif cell1_text == 'علم الدولة':
                    country_flag = cells[1].find('img')['src']
                elif cell1_text == 'عملة البلد ISO':
                    currency = cell2_text

        try:
            country = pycountry.countries.get(name=country_name)
            flag = country.flag if country else ""
        except:
            flag = ""

        end_time = time.time()
        duration = int(end_time - start_time)

        msg = f"""
𝗕𝗜𝗡 𝗟𝗼𝗼𝗸𝘂𝗽 𝗥𝗲𝘀𝘂𝗹𝘁 🔍

𝗕𝗜𝗡 ⇾ {P[:6]} 

𝗜𝗻𝗳𝗼 ⇾ {brand} - {card_type}  - {card_level}
𝐈𝐬𝐬𝐮𝐞𝐫 ⇾{bank}
𝐂𝐨𝐮𝐧𝐭𝐫𝐲 ⇾ {country_name} {flag}
━━━━━━━━━━━━━━━━━
◆ 𝐁𝐘: {owner_us}
"""
        bot.delete_message(message.chat.id, kg.message_id)
        bot.reply_to(message, msg)
    except:
        bot.reply_to(message, f"𝙐𝙣𝙡𝙤𝙤𝙠 𝘽𝙄𝙉 𝙏𝙧𝙮 𝙖𝙣𝙤𝙩𝙝𝙚𝙧🔎")
        
def generate_cards(bin, count, expiry_month=None, expiry_year=None, use_backticks=False):
    cards = set()
    while len(cards) < count:
        try:
            card_number = bin + str(random.randint(0, 10**(16-len(bin)-1) - 1)).zfill(16-len(bin))
            if luhn_check(card_number):
                expiry_date = generate_expiry_date(current_year, current_month, expiry_month, expiry_year)
                cvv = str(random.randint(0, 999)).zfill(3)
                card = f"{card_number}|{expiry_date['month']}|{expiry_date['year']}|{cvv}"
                if use_backticks:
                    card = f"`{card}`"
                cards.add(card)
        except ValueError:
            continue
    return list(cards)

def generate_expiry_date(current_year, current_month, expiry_month=None, expiry_year=None):
    month = str(expiry_month if expiry_month and expiry_month != 'xx' else random.randint(1, 12)).zfill(2)
    year = str(expiry_year if expiry_year and expiry_year != 'xx' else random.randint(current_year, current_year + 5)).zfill(2)
    if int(year) == current_year and int(month) < current_month:
        month = str(random.randint(current_month, 12)).zfill(2)
    return {"month": month, "year": year}

def luhn_check(number):
    def digits_of(n):
        return [int(d) for d in str(n)]
    digits = digits_of(number)
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]
    checksum = sum(odd_digits)
    for d in even_digits:
        checksum += sum(digits_of(d * 2))
    return checksum % 10 == 0
async def get_last_messages(username, limit, bin=None):
    async with TelegramClient(phone_number, api_id, api_hash) as client:
        try:
            entity = await client.get_entity(username)
            messages = await client.get_messages(entity, limit=limit)

            matching_texts = []
            card_pattern = r'(\d{15,16})[^0-9]+([0-9]{1,2})[^0-9]+([0-9]{2,4})[^0-9]+([0-9]{3,4})'

            for message in messages:
                if message.text:
                    match = re.search(card_pattern, message.text)
                    if match:
                        formatted_text = f"{match.group(1)}|{match.group(2)}|{match.group(3)}|{match.group(4)}"
                        if bin is None or formatted_text.startswith(bin):
                            matching_texts.append(formatted_text)

            return "\n".join(matching_texts), entity.title
        except Exception as e:
            print(f"Error: {e}")
            return None, None

def save_to_file(text):
    if os.path.exists(f'Generated_Cards_{owner_name}.txt'):
        os.remove(f'Generated_Cards_{owner_name}.txt')
    with open(f'Generated_Cards_{owner_name}.txt', 'w') as file:
        file.write(text)


@bot.message_handler(commands=['genfile'])
def send_sc_messages(message):
    with open('data.json') as f:
	   	data = json.load(f)
	   	user_id = str(message.from_user.id)
	   	
    chat_id = message.chat.id
    initial_message = bot.reply_to(message, "Genrateing Started...⏳")
    command_parts = message.text.split()

    if len(command_parts) < 3:
        bot.edit_message_text(chat_id=chat_id, message_id=initial_message.message_id, 
                              text="Command format: /genfile bin amount")
        return

    input_data = command_parts[1]
    limit = int(command_parts[2])

    if input_data.isdigit() and len(input_data) >= 6:
        bin = input_data
        count = limit
        if count > 9000:
        	time.sleep(1)
        	bot.delete_message(chat_id=chat_id, message_id=initial_message.message_id)
        	bot.send_message(message.chat.id,text='اكبر عدد للكومبو هو 9000')
        	return
        cards = generate_cards(bin, count)
        file_path = f"Generated_Cards_{count}_{bin}_{owner_name}.txt"

        with open(file_path, "w") as file:
            file.write("\n".join(cards))

        bin_info = get_bin_info(bin[:6])
        bin_info = process_bin_info(bin[:6])


        additional_info = (f'''
            ●●●●●●●●●●●

• Bin ~ {bin[:10]}\n
• Amount ~ {count}\n
𝗜𝗻𝗳𝗼: {bin_info['brand']} - {bin_info['card_type']} - {bin_info['card_level']}
𝐈𝐬𝐬𝐮𝐞𝐫: {bin_info['bank']}
𝗖𝗼𝘂𝗻𝘁𝗿𝘆: {bin_info['country_name']} {bin_info['flag']}
●●●●●●●●●●●
        ''')

        with open(file_path, "rb") as file:
            bot.send_document(chat_id, file, caption=additional_info)
            os.remove(file_path)
            bot.delete_message(chat_id=chat_id, message_id=initial_message.message_id)
print("تم تشغيل البوت يا سعود باشا")
while True:
    try:
        bot.polling(non_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(15) 
