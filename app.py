from flask import Flask, request, jsonify
from datetime import datetime
import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import urllib3
import base64
import json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

def encrypt_api(plain_text):
    plain_text = bytes.fromhex(plain_text)
    key = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    iv = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
    cipher = AES.new(key, AES.MODE_CBC, iv)
    cipher_text = cipher.encrypt(pad(plain_text, AES.block_size))
    return cipher_text.hex()

def decode_jwt(token):
    """فك تشفير التوكن JWT لاستخراج البيانات"""
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None
        
        payload = parts[1]
        
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += '=' * padding
        
        
        decoded_bytes = base64.urlsafe_b64decode(payload)
        decoded_data = json.loads(decoded_bytes)
        
        return decoded_data
    except Exception as e:
        print(f"Error decoding JWT: {e}")
        return None

def get_server_from_region(region):
    """تحديد السيرفر بناءً على المنطقة"""
    server_mapping = {
        "EUROPE": "Europe Server",
        "ASIA": "Asia Server",
        "MIDDLE_EAST": "Middle East Server",
        "NORTH_AMERICA": "North America Server",
        "SOUTH_AMERICA": "South America Server",
        
    }
    return server_mapping.get(region, f"Unknown Server ({region})")

def TOKEN_MAKER(OLD_ACCESS_TOKEN, NEW_ACCESS_TOKEN, OLD_OPEN_ID, NEW_OPEN_ID, uid):
    now = datetime.now()
    now = str(now)[:len(str(now)) - 7]
    data = bytes.fromhex('1a13323032362d30322d31342032303a32363a3437220966726565206669726528013a08312e3132332e3138422a416e64726f6964204f5320372e312e32202f204150492d323520284e484734374f2f34303531353030294a0848616e6468656c64520754656c4b696c615a045749464960e80c68d00572033332307a1d41524d3634204650204153494d4420414553207c2032303030207c20388001801f8a010c4d616c692d473532204d433292013e4f70656e474c20455320332e322076312e72323070302d303172656c302e64316136313862363037356232656266303737353764336361636236386365329a012b476f6f676c657c35313066373266312d366538342d346432362d383133622d376439383137303965326630a20100aa0102656eb201203133633536653036353362653636376161653631333632383939333931386139ba010134c2010848616e6468656c64ca010c476f6f676c6520506978656cd201025347ea014035636363633338646638373863303131613465643332636135356365333436663163366130336465623034326436396165306364666462346265663133326361f00101ca020754656c4b696c61d2020457494649ca03203734323862323533646566633136343031386336303461316562626665626466e003e2f506e803baae03f0038010f803d0088004baae038804e2f5069004baae039804e2f506c80403d204282f646174612f6170702f636f6d2e6474732e667265656669726574682d312f6c69622f61726d3634e00401ea044865363261623933353464386662356662303831646233333861636233333439317c2f646174612f6170702f636f6d2e6474732e667265656669726574682d312f626173652e61706bf00403f804028a050236349a050a32303139313139383437a80503b205094f70656e474c455332b805ff01c00504d2050a4d796d656e73696e6768da050148e005ad8d06ea0507616e64726f6964f205704b71734854394d57786d3439366c6a476362396a50504c312f32554d6d59567777644d54564b4b394b6745466f43594b46742b6a35306779326d5a77514d6d6b42314f7047414e462f792f6b5864767365413637556c5335616d3177443354433755643572783957444b74676e7475558806019a060134a2060134b2060940574412565b055132')
    data = data.replace(OLD_OPEN_ID.encode(), NEW_OPEN_ID.encode())
    data = data.replace(OLD_ACCESS_TOKEN.encode(), NEW_ACCESS_TOKEN.encode())
    d = encrypt_api(data.hex())
    Final_Payload = bytes.fromhex(d)
    
    headers = {
        "Host": "loginbp.ggpolarbear.com",
        "X-Unity-Version": "2018.4.36f1",
        "Accept": "*/*",
        "Authorization": "Bearer",
        "ReleaseVersion": "OB53",
        "X-GA": "v1 1",
        "Accept-Encoding": "gzip, deflate, br",
        "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
        "Content-Type": "application/x-www-form-urlencoded",
        "Content-Length": str(len(Final_Payload)),
        "User-Agent": "Free%20Fire/2019119624 CFNetwork/3826.500.111.2.2 Darwin/24.4.0",
        "Connection": "keep-alive"
    }
    
    URL = "https://loginbp.ggpolarbear.com/MajorLogin"
    RESPONSE = requests.post(URL, headers=headers, data=Final_Payload, verify=False)
    
    if RESPONSE.status_code == 200:
        if len(RESPONSE.text) < 10:
            return False
        BASE64_TOKEN = RESPONSE.text[RESPONSE.text.find("eyJhbGciOiJIUzI1NiIsInN2ciI6IjEiLCJ0eXAiOiJKV1QifQ"):-1]
        second_dot_index = BASE64_TOKEN.find(".", BASE64_TOKEN.find(".") + 1)
        BASE64_TOKEN = BASE64_TOKEN[:second_dot_index + 44]
        return BASE64_TOKEN
    else:
        print(f"MajorLogin failed with status: {RESPONSE.status_code}")
        print(f"Response: {RESPONSE.text}")
        return False

@app.route('/get', methods=['GET'])
def check_token():
    try:
        uid = request.args.get('uid')
        password = request.args.get('password')
        
        if not uid or not password:
            return jsonify({
                "status": "error",
                "message": "Missing uid or password parameter",
                "TEAM": "x64",
                "Dev": "@DRAGON"
            })
        
        
        TEAM = "x64"
        DEV = "@DRAGON"
        
        url = "https://100067.connect.garena.com/oauth/guest/token/grant"
        headers = {
            "Host": "100067.connect.garena.com",
            "User-Agent": "GarenaMSDK/4.0.19P4(G011A ;Android 9;en;US;)",
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "close",
        }
        data = {
            "uid": f"{uid}",
            "password": f"{password}",
            "response_type": "token",
            "client_type": "2",
            "client_secret": "",
            "client_id": "100067",
        }
        
        response = requests.post(url, headers=headers, data=data)
        
        try:
            garena_data = response.json()
            print("RESPONSE JSON:", garena_data)
        except Exception as e:
            print("FAILED TO PARSE JSON:", response.text)
            return jsonify({
                "status": "error", 
                "message": "Invalid response from Garena",
                "TEAM": TEAM,
                "Dev": DEV
            })

        if "access_token" not in garena_data or "open_id" not in garena_data:
            return jsonify({
                "status": "error", 
                "message": f"Missing keys in response: {garena_data}",
                "TEAM": TEAM,
                "Dev": DEV
            })

        NEW_ACCESS_TOKEN = garena_data['access_token']
        NEW_OPEN_ID = garena_data['open_id']
        
        
        access_token_garena = garena_data.get('access_token', 'N/A')
        
        OLD_ACCESS_TOKEN = "5cccc38df878c011a4ed32ca55ce346f1c6a03deb042d69ae0cdfdb4bef132ca"
        OLD_OPEN_ID = "13c56e0653be667aae613628993918a9"
        
        token = TOKEN_MAKER(OLD_ACCESS_TOKEN, NEW_ACCESS_TOKEN, OLD_OPEN_ID, NEW_OPEN_ID, uid)
        
        if token:
           
            token_data = decode_jwt(token)
            
            if token_data:
            
                account_id = token_data.get('account_id', 'N/A')
                nickname = token_data.get('nickname', 'N/A')
                noti_region = token_data.get('noti_region', 'N/A')
                lock_region = token_data.get('lock_region', 'N/A')
                external_id = token_data.get('external_id', 'N/A')
                country_code = token_data.get('country_code', 'N/A')
                external_uid = token_data.get('external_uid', 'N/A')
                
                
                exp_timestamp = token_data.get('exp', 'N/A')
                exp_date = 'N/A'
                if exp_timestamp != 'N/A':
                    try:
                        exp_date = datetime.fromtimestamp(exp_timestamp).strftime('%Y-%m-%d %H:%M:%S')
                    except:
                        exp_date = str(exp_timestamp)
                
                
                server = get_server_from_region(lock_region or noti_region)
                
                return jsonify({
                    "status": "success",
                    "token": token,
                    "access_token": access_token_garena,  
                    "account_info": {
                        "account_id": account_id,
                        "uid": uid,
                        "password": password,
                        "external_uid": external_uid,
                        "nickname": nickname,
                        "server": server,
                        "region": lock_region or noti_region,
                        "country_code": country_code,
                        "external_id": external_id,
                        "token_expiry": exp_date
                    },
                    "garena_tokens": {  
                        "access_token": access_token_garena,
                        "open_id": garena_data.get('open_id', 'N/A'),
                        "refresh_token": garena_data.get('refresh_token', 'N/A'),
                        "expires_in": garena_data.get('expires_in', 'N/A'),
                        "scope": garena_data.get('scope', 'N/A')
                    },
                    "decoded_token": token_data,
                    "response_data": garena_data,  
                    "TEAM": TEAM,
                    "Dev": DEV
                })
            else:
               
                return jsonify({
                    "status": "success",
                    "token": token,
                    "access_token": access_token_garena,  
                    "account_info": {
                        "uid": uid,
                        "password": password,
                        "message": "Token generated successfully but could not decode for additional info"
                    },
                    "garena_tokens": {
                        "access_token": access_token_garena,
                        "open_id": garena_data.get('open_id', 'N/A')
                    },
                    "TEAM": TEAM,
                    "Dev": DEV
                })
        else:
            return jsonify({
                "status": "failure", 
                "message": "Failed to generate token",
                "TEAM": TEAM,
                "Dev": DEV
            })
    except Exception as e:
        return jsonify({
            "status": "error", 
            "message": str(e),
            "TEAM": "x64",
            "Dev": "@DRAGON"
        })

@app.route('/decode_token', methods=['GET'])
def decode_token_endpoint():
    try:
        token = request.args.get('token')
        if not token:
            return jsonify({"status": "error", "message": "Token missing"})
        
        token_data = decode_jwt(token)
        
        if token_data:
           
            account_id = token_data.get('account_id', token_data.get('uid', 'N/A'))
            nickname = token_data.get('nickname', 'N/A')
            
            
            region = token_data.get('region', token_data.get('lock_region', token_data.get('noti_region', 'N/A')))
            
          
            external_id = token_data.get('external_id', token_data.get('access_token', 'N/A'))
            
            exp_timestamp = token_data.get('exp', 'N/A')
            exp_date = 'N/A'
            if exp_timestamp != 'N/A':
                try:
                    exp_date = datetime.fromtimestamp(exp_timestamp).strftime('%Y-%m-%d %H:%M:%S')
                except:
                    exp_date = str(exp_timestamp)
            
         
            server = get_server_from_region(region)
            
            return jsonify({
                "status": "success",
                "decoded_token": token_data,
                "account_info": {
                    "account_id": account_id,
                    "nickname": nickname,
                    "server": server,
                    "region": region,
                    "country_code": token_data.get('country_code', 'N/A'),
                    "external_id": external_id,
                    "token_expiry": exp_date
                },
                "TEAM": "x64",
                "Dev": "@DRAGON"
            })
        else:
            return jsonify({"status": "error", "message": "Failed to decode token"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=25715, debug=True)