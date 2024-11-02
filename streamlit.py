import streamlit as st
import openai
from googletrans import Translator
import requests
from dotenv import load_dotenv
import os

# Load enviroment variables
load_dotenv()

# Translator 객체 생성
translator = Translator()

# Set up OpenAI API key
openai.api_key = st.secrets["OPENAI_API_KEY"]

# Weather API key setup
weather_api_key = "2b37554bcd393acdcb83051693df625b"

# Function to get weather information
def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api_key}&units=metric&lang=kr"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        if 'main' in data and 'weather' in data:
            temp = data['main'].get('temp')
            feels_like = data['main'].get('feels_like')
            temp_min = data['main'].get('temp_min')
            temp_max = data['main'].get('temp_max')
            weather_description = data['weather'][0].get('description')

            return temp, feels_like, temp_min, temp_max, weather_description
        else:
            st.error("날씨 정보를 가져오는 데 문제가 발생했습니다.")
            return None, None, None, None, None
    else:
        # Enhanced error message
        error_message = response.json().get("message", "API 요청이 실패했습니다.")
        st.error(f"Error {response.status_code}: {error_message}")
        return None, None, None, None, None

# Few-shot 예시를 문자열로 정의
few_shot_examples = """
** 사용자 질문 예시 1 **
- 성별: 남자
- 나이: 25
- 날짜: 11/02
- 지역: 서울
- 목적: 데이트
- 원하는 스타일:
- 기타: 흰 색 셔츠를 바탕으로 입고 싶어.

** 답변 예시 1 **
1.
11월 2일 서울의 날씨는 아침 최저 기온 10도, 낮 최고 기온 23도로 예상되며, 약간 흐리고 쾌적한 날씨가 예상됩니다.

2. 
- 아우터: 아침과 저녁의 쌀쌀함을 대비해 네이비나 그레이 색상의 얇은 재킷이나 가디건을 착용하세요.
- 하의: 다크 블루나 차콜 그레이 색상의 슬림 핏 청바지나 면바지를 선택하여 깔끔한 인상을 줄 수 있습니다.
- 신발: 브라운이나 블랙 색상의 로퍼나 스니커즈로 편안하면서도 세련된 느낌을 연출하세요.
- 액세서리: 심플한 디자인의 손목시계나 가죽 벨트로 포인트를 주면 전체적인 스타일을 완성할 수 있습니다.

3.
아침에는 아우터를 착용해 보온을 유지하고, 낮에는 셔츠만으로 가볍게 스타일링하세요. 소매를 걷어 캐주얼한 느낌을 더할 수 있으며, 저녁에는 다시 아우터를 착용해 쌀쌀함에 대비하세요.
이러한 조합은 데이트에 적합한 세련되고 단정한 이미지를 연출할 수 있습니다.

------------------------------------

** 사용자 질문 예시 2 **
- 성별: 여자
- 나이: 52
- 날짜: 11/02
- 지역: 부산
- 목적: 계모임 참석
- 원하는 스타일: 우아한 사모님

** 답변 예시 2 **
1.
부산은 11월 2일 아침 최저 기온 12도, 낮 최고 기온 20도로 온화한 편이지만, 바닷바람이 있어 쌀쌀함을 느낄 수 있습니다.

2.
- 아우터: 베이지나 크림 색상의 트렌치코트나 얇은 울 코트를 선택해 우아한 분위기를 더해 보세요. 코트 길이는 무릎 아래로 내려오는 스타일이 고급스러운 느낌을 줍니다.
- 상의: 실크나 새틴 소재의 블라우스를 추천합니다. 색상은 파스텔 톤이나 크림 색상으로 고급스러움을 강조할 수 있습니다.
- 하의: 톤을 맞춘 슬랙스나 A라인 스커트로 차분하고 단정한 인상을 줄 수 있도록 하세요. 네이비나 다크 브라운 색상이 적당합니다.
- 신발: 낮은 굽의 로퍼나 클래식한 펌프스를 추천드립니다. 베이지나 카멜 색상이 전체적인 코디와 잘 어울립니다.
- 액세서리: 진주 목걸이나 심플한 골드 귀걸이로 마무리해 포인트를 주면 더욱 우아해 보일 것입니다. 작은 클러치백을 추가해 가벼운 포인트를 주는 것도 좋습니다.

3.
아침과 저녁에는 트렌치코트로 보온을 유지하고, 낮에는 블라우스와 슬랙스(또는 스커트)만으로 가볍게 스타일링해 우아함을 살리세요.
"""

st.title("I'm your Stylist")

# Step 1: Get user input for gender, destination, and occasion
gender = st.selectbox("성별을 선택하세요:", ["남성", "여성", "기타"])
age_group = st.selectbox("나이대를 선택하세요:", ["10대", "20대", "30대", "40대", "50대 이상"])
date = st.date_input("날짜를 선택하세요:")
location = st.text_input("어느 지역인가요? (예: 서울, 뉴욕 등)")
purpose = st.text_input("목적은 무엇인가요? (예: 데이트, 회사, 모임 등)")
style_preference = st.text_input("원하는 스타일을 입력하세요: (예: 캐주얼, 포멀 등)")
additional_notes = st.text_input("기타 참고 사항을 입력하세요 (예: 흰 셔츠를 바탕으로 입고 싶어)")

# Fetch and display the weather when the user enters a location
if location:
    location_en = translator.translate(location, src='ko', dest='en').text
    temp, feels_like, temp_min, temp_max, description = get_weather(location_en)
    if temp is not None:
        st.write(f"{location_en}의 현재 온도: {temp}°C")
        st.write(f"{location_en}의 체감 온도: {feels_like}°C")
        st.write(f"{location_en}의 날씨 설명: {description}")
else:
    location_en = ""
    st.warning("위치를 입력해주세요.")

# Step 2: Process the input when the user clicks 'Generate Recommendation'
if st.button("추천 생성하기"):
    if all([gender, age_group, date, location, purpose, style_preference]):
         # Step 3: Generate outfit description with GPT using few-shot prompt
            user_prompt = f"""
            당신은 스타일리스트입니다. 사용자의 정보 및 날짜가 주어졌을 때, 이를 바탕으로 스타일을 추천해주는 것이 당신의 목표입니다.

            요약 결과 조건:
            1. 문장은 항상 존댓말로 작성합니다.
            2. 답변은 총 세 문단으로 나누어서 답변하고 번호를 붙입니다. 
               1. 사용자 정보와 날씨를 기반으로 요약하여 문단 작성
               2. 부위 별로 옷을 추천하여 문단 작성 
               3. 하루 동안의 스타일 조언과 요약하여 문단 작성
            3. 사용자 정보와 날짜를 기반으로 요약하여 작성합니다.
               예) 11월 3일 광주광역시의 날씨는 아침 최저기온 14℃, 낮 최고기온 21℃로 예상되며, 하루 종일 흐린 날씨가 예상됩니다.
            4. 부위 별로 옷을 추천합니다. 
               예) 상의: 얇은 니트, 하의: 청바지, 신발: 로퍼
            5. 하루 동안 스타일링에 대한 조언과 요약을 제공합니다.
               예) 아침엔 재킷으로 보온을 유지하고, 낮에는 가볍게 스타일링하세요.

            {few_shot_examples}

            ** 사용자 질문 **
            - 성별: {gender}
            - 나이: {age_group}
            - 날짜: {date}
            - 지역: {location}
            - 목적: {purpose}
            - 원하는 스타일: {style_preference}
            - 기타 사항: '{additional_notes}'

            ** 답변 예시 **
            """
        
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a fashion expert providing outfit suggestions."},
                    {"role": "user", "content": user_prompt}
                ]
            )
        
            outfit_description = response['choices'][0]['message']['content'].strip()
            st.write("추천 코디 설명:")
            st.write(outfit_description)
            
                        # 이미지 프롬프트 생성
            image_prompt = (
                "The layout includes one essential clothing item for each category, with items and accessories arranged neatly and evenly spaced on a flat surface. "
                "The image is photographed from a top-down view to create a clean and organized appearance. "
                "The items should look realistic, detailed, and true-to-life, as if they were actual clothing pieces laid out on display. "
                f"{outfit_description}"
            )

            

            # DALL-E API 호출을 통해 이미지 생성
            image_response = openai.Image.create(
                prompt=image_prompt,
                n=1,
                size="512x512"
            )

            # 생성된 이미지 표시
            image_url = image_response['data'][0]['url']
            st.image(image_url, caption="추천 코디 이미지")
            
            client_id = "gNO4TLjnSRgd81oJxi7w"
            client_secret = "FAmPs8N4wF"

            openai.api_key = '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'

            #standard_Request_Cloth = "You're an expert at recommending clothes. You'll be asked for gender, age, date, location, purpose, and style preferences, and you'll need to make recommendations based on those details. Clothing information is organized into outerwear, tops, bottoms, shoes, and accessories, and each description is formatted as clothing:information."
            standardMessage = "You extract important words from information about clothes in sentences beginning with 2. The structure of the paragraph is: 1. weather information, 2. description of the clothes, 3. additional comments. The data conveyed in 2. is a sentence describing a specific piece of clothing and its characteristics. The sentence is organized as part: description. The sentence contains several parts of clothing. You must answer in the form of color + adjective + article of clothing by combining a word with a characteristic corresponding to the part of clothing and an article of clothing in the sentence. The number of clothes in your answer must be the same as the number of clothes in the question. When there are multiple adjectives or clothes in a question, only one result should be written. The final answer format is Clothes Type: Combined Clothes Description. Separate each part of the garment with an enter. Answers must be written in Korean. Delete special characters except Hangul, :, and space."

            class chatbot():
                memory_size = 5
                gpt_standard_messages = [ {"role": "system", "content": standardMessage} ]  
                
                def setStandardMessage(self, msg):
                    self.gpt_standard_messages = [ {"role": "system", "content": msg} ] 
                
                def set_memory_size(self, memory_size ) :
                    self.memory_size = memory_size
                    
                
                def gpt_send_msg(self, question:str ) : 
                    # 메시지 설정하기
                    self.gpt_standard_messages.append( {"role": "user", "content": question} )

                    # ChatGPT API 호출하기
                    response = openai.ChatCompletion.create(
                        model="gpt-4",
                        messages=self.gpt_standard_messages,
                        temperature=0.2  # 원하는 temperature 값으로 설정 (기본값은 0.8)
                    )
                    
                    answer = response['choices'][0]['message']['content']
                    self.gpt_standard_messages.append( {"role": "assistant", "content": answer}  )
                    if self.memory_size*2 < len( self.gpt_standard_messages ): 
                        self.gpt_standard_messages.pop(1)
                        self.gpt_standard_messages.pop(1)
                        
                    splitAnswer = answer.split('\n')
                    
                    for i in range(len(splitAnswer)):
                        if len(splitAnswer[i].split(": "))  > 1 : 
                            splitAnswer[i] = splitAnswer[i].split(": ")[1]

                        
                    return splitAnswer
           

            request2 = "성별: 여자, 나이: 16, 날짜: 8/15, 지역: 제주도, 목적: 수학여행, 원하는 스타일: "

            question1 = "아우터: 아침과 저녁의 쌀쌀함을 대비해 네이비나 그레이 색상의 얇은 재킷이나 가디건을 착용하세요. 하의: 다크 블루나 차콜 그레이 색상의 슬림 핏 청바지나 면바지를 선택하여 깔끔한 인상을 줄 수 있습니다. 신발: 브라운이나 블랙 색상의 로퍼나 스니커즈로 편안하면서도 세련된 느낌을 연출하세요. 액세서리: 심플한 디자인의 손목시계나 가죽 벨트로 포인트를 주면 전체적인 스타일을 완성할 수 있습니다."
            question2 = "아우터: 얇은 가디건이나 린넨 셔츠를 챙겨 실내에서 에어컨 바람을 막아주는 용도로 사용해 보세요. 화이트나 라이트 베이지 색상이 무난하게 어울립니다. 상의: 통기성 좋은 면 소재의 반팔 티셔츠나 민소매 티셔츠를 추천합니다. 밝은 컬러나 파스텔 색상이 여름과 잘 어울리며, 화사한 인상을 줄 수 있습니다. 하의: 편안한 착용감을 위해 린넨 반바지나 통이 넓은 슬랙스를 선택해 주세요. 라이트 그레이, 민트색 같은 시원한 색상이 좋습니다. 신발: 장시간 걷기 편한 스니커즈나 스포츠 샌들을 추천합니다. 활동이 많으므로 발에 무리가 가지 않도록 쿠션감이 좋은 신발을 선택하세요. 액세서리: 자외선 차단을 위해 버킷햇이나 캡 모자를 착용하고, 작은 크로스백을 들어 간단한 소지품을 휴대하면 편리합니다."
            question3 = "아우터: 가볍고 편안한 카키색 야상 재킷이나 얇은 청재킷을 추천드립니다. 이동 시에는 쉽게 벗어 휴대할 수 있어 실용적입니다. 상의: 화사한 봄 느낌을 살리기 위해 밝은 컬러의 폴로 셔츠나 면 티셔츠를 선택해 보세요. 화이트, 베이지, 혹은 파스텔 색상이 좋습니다. 하의: 베이지색이나 네이비색의 면바지나 치노 팬츠로 캐주얼하면서도 단정한 인상을 줄 수 있습니다. 신발: 장시간 걸어도 편안한 스니커즈나 로우컷 운동화를 추천합니다. 화이트나 베이지 톤이 상의와 잘 어울립니다. 액세서리: 캡 모자나 심플한 손목시계로 실용성을 더하고, 작은 백팩이나 크로스백을 매치해 나들이의 편리함을 살려 보세요."
            question4 = "아우터: 베이지나 크림 색상의 트렌치코트나 얇은 울 코트를 선택해 우아한 분위기를 더해 보세요. 코트 길이는 무릎 아래로 내려오는 스타일이 고급스러운 느낌을 줍니다. 상의: 실크나 새틴 소재의 블라우스를 추천합니다. 색상은 파스텔 톤이나 크림 색상으로 고급스러움을 강조할 수 있습니다. 하의: 톤을 맞춘 슬랙스나 A라인 스커트로 차분하고 단정한 인상을 줄 수 있도록 하세요. 네이비나 다크 브라운 색상이 적당합니다. 신발: 낮은 굽의 로퍼나 클래식한 펌프스를 추천드립니다. 베이지나 카멜 색상이 전체적인 코디와 잘 어울립니다. 액세서리: 진주 목걸이나 심플한 골드 귀걸이로 마무리해 포인트를 주면 더욱 우아해 보일 것입니다. 작은 클러치백을 추가해 가벼운 포인트를 주는 것도 좋습니다."

            question5 = "    1. 부산은 11월 2일 아침 최저 기온 12도, 낮 최고 기온 20도로 온화한 편이지만, 바닷바람이 있어 쌀쌀함을 느낄 수 있습니다.  2.  - 아우터: 베이지나 크림 색상의 트렌치코트나 얇은 울 코트를 선택해 우아한 분위기를 더해 보세요. 코트 길이는 무릎 아래로 내려오는 스타일이 고급스러운 느낌을 줍니다. - 상의: 실크나 새틴 소재의 블라우스를 추천합니다. 색상은 파스텔 톤이나 크림 색상으로 고급스러움을 강조할 수 있습니다. - 하의: 톤을 맞춘 슬랙스나 A라인 스커트로 차분하고 단정한 인상을 줄 수 있도록 하세요. 네이비나 다크 브라운 색상이 적당합니다. - 신발: 낮은 굽의 로퍼나 클래식한 펌프스를 추천드립니다. 베이지나 카멜 색상이 전체적인 코디와 잘 어울립니다. - 액세서리: 진주 목걸이나 심플한 골드 귀걸이로 마무리해 포인트를 주면 더욱 우아해 보일 것입니다. 작은 클러치백을 추가해 가벼운 포인트를 주는 것도 좋습니다.  3. 아침과 저녁에는 트렌치코트로 보온을 유지하고, 낮에는 블라우스와 슬랙스(또는 스커트)만으로 가볍게 스타일링해 우아함을 살리세요."
            question6 = "    1.    11월 2일 서울의 날씨는 아침 최저 기온 10도, 낮 최고 기온 23도로 예상되며, 약간 흐리고 쾌적한 날씨가 예상됩니다. 2. - 아우터: 아침과 저녁의 쌀쌀함을 대비해 네이비나 그레이 색상의 얇은 재킷이나 가디건을 착용하세요.- 하의: 다크 블루나 차콜 그레이 색상의 슬림 핏 청바지나 면바지를 선택하여 깔끔한 인상을 줄 수 있습니다.- 신발: 브라운이나 블랙 색상의 로퍼나 스니커즈로 편안하면서도 세련된 느낌을 연출하세요.- 액세서리: 심플한 디자인의 손목시계나 가죽 벨트로 포인트를 주면 전체적인 스타일을 완성할 수 있습니다. 3. 아침에는 아우터를 착용해 보온을 유지하고, 낮에는 셔츠만으로 가볍게 스타일링하세요. 소매를 걷어 캐주얼한 느낌을 더할 수 있으며, 저녁에는 다시 아우터를 착용해 쌀쌀함에 대비하세요. 이러한 조합은 데이트에 적합한 세련되고 단정한 이미지를 연출할 수 있습니다."

            my_chatbot = chatbot()

            #my_chatbot.setStandardMessage(standard_Request_Cloth)
            #answer_1 = my_chatbot.gpt_send_msg(request2)


            #print("\n---------- next step -----------\n")

            my_chatbot.setStandardMessage(standardMessage)
            answer = my_chatbot.gpt_send_msg(response['choices'][0]['message']['content'])


            # 검색할 항목 리스트
            #List = ["무신사 네이비 자켓", "에이블리 빨간 목도리", "여성용 검정 손목시계", "힙한 모자"]

            # 반복문을 통해 각 항목을 검색하고, 결과를 2개씩 출력
            for item in answer:
                # 각 아이템을 query에 넣어서 요청 URL 생성
                naver_open_api = f'https://openapi.naver.com/v1/search/shop.json?query={item}&display=2'
                
                # 헤더 설정
                header_params = {"X-Naver-Client-Id": client_id, "X-Naver-Client-Secret": client_secret}
                res = requests.get(naver_open_api, headers=header_params)
                
                # 요청 성공 여부 확인
                if res.status_code == 200:
                    data = res.json()
                    #print(f'\n검색어: "{item}"')
                    st.write(f'\n<{item}>')

                    
                    # 각 아이템의 검색 결과를 최대 2개까지 출력
                    for index, result in enumerate(data['items']):
                        # <b> 태그 제거
                        title = result['title'].replace("<b>", "").replace("</b>", "")
                        st.write(f"{index + 1}. {title}")
                        st.write(f"   링크: {result['link']}")
                        #print(f"   이미지 URL: {result['image']}")
                else:
                    st.write(f"Error Code: {res.status_code} - 검색어: {item}")

            
            
