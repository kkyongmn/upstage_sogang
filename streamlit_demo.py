import streamlit as st
import openai
from googletrans import Translator
import requests
from weather import get_weather
from chatbot_module import chatbot
from few_shot_ex import few_shot_examples
from config import Config
from naver_search import search_naver_shopping
from translate import translate_text


# Set up OpenAI API key
openai.api_key = Config.OPENAI_API_KEY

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
    location_en = translate_text(location)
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
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a fashion expert providing outfit suggestions."},
                {"role": "user", "content": user_prompt}
            ]
        )
    
        outfit_description = response['choices'][0]['message']['content'].strip()
        st.write("추천 코디 설명:")
        st.write(outfit_description)
        
        standardMessage = "You extract important words from information about clothes in sentences beginning with 2. The structure of the paragraph is: 1. weather information, 2. description of the clothes, 3. additional comments. The data conveyed in 2. is a sentence describing a specific piece of clothing and its characteristics. The sentence is organized as part: description. The sentence contains several parts of clothing. You must answer in the form of color + adjective + article of clothing by combining a word with a characteristic corresponding to the part of clothing and an article of clothing in the sentence. The number of clothes in your answer must be the same as the number of clothes in the question. When there are multiple adjectives or clothes in a question, only one result should be written. The final answer format is Clothes Type: Combined Clothes Description. Separate each part of the garment with an enter. Answers must be written in Korean. Delete special characters except Hangul, :, and space."       
        my_chatbot = chatbot()
        my_chatbot.setStandardMessage(standardMessage)
        answer = my_chatbot.gpt_send_msg(response['choices'][0]['message']['content'])
        search_results = search_naver_shopping(answer)
        index = 0
        outerwear = ''
        top = ''
        bottom = ''
        shoes = ''
        accessories = ''
        
        for item, results in search_results.items():
            if index == 0:
                index += 1
                outerwear = item
            elif index == 1:
                index += 1
                top = item
            elif index == 2:
                index += 1
                bottom = item
            elif index == 3:
                index += 1
                shoes = item
            else:
                accessories = item             
                
        print("gender: ", gender)
        print("age: ", age_group)
        print("outer: ", outerwear)
        print("top: ", top)
        print("bottom: ", bottom)
        print("shoes: ", shoes)
        print("accessories: ", accessories)

        # 검색할 항목 리스트
        #List = ["무신사 네이비 자켓", "에이블리 빨간 목도리", "여성용 검정 손목시계", "힙한 모자"]
        # 반복문을 통해 각 항목을 검색하고, 결과를 2개씩 출력
       
        image_prompt = (
            f"A top-down view of a neatly arranged, organized flat-lay featuring clothing items for a {gender}."
            "The layout includes one essential clothing item for each category, with items and accessories arranged neatly and evenly spaced on a flat surface. "
            "The image is photographed from a top-down view to create a clean and organized appearance. "
            f"Outfit details must include: top: {top}, bottom: {bottom}, outerwear: {outerwear} for {gender}"
            " Each item is photorealistic with realistic textures, natural folds, and shadows to make it look like real clothing."
            " Photographed in soft, diffused lighting to enhance realism."
            " The background is a neutral, matte color to avoid distractions and emphasize the details of each item."
            #f"{outfit_items_description}"
        )
        
        #         image_prompt = (
        #     f"A stylish, top-down view of an outfit layout tailored for a {gender}."
        #     "The layout includes one essential clothing item for each category, with items and accessories arranged neatly and evenly spaced on a flat surface. "
        #     "The image is photographed from a top-down view to create a clean and organized appearance. "
        #     f"The outfit consists of a {top} as the main top piece, paired with a {bottom} for the bottom."
        #     f"To provide warmth, an {outerwear} is included."
        #     f"The footwear includes {shoes}, chosen for both style and comfort."
        #     f"To complete the look, accessories such as {accessories} are added."
        #     "Each item should look realistic, detailed, and true-to-life, as if they were actual clothing pieces laid out on display. "
        #     #f"{outfit_items_description}"
        # )

        # DALL-E API 호출을 통해 이미지 생성
        image_response = openai.Image.create(
            prompt=image_prompt,
            n=1,
            size="1024x1024"
        )

        # 생성된 이미지 표시
        image_url = image_response['data'][0]['url']
        st.image(image_url, caption="추천 코디 이미지")

        # 검색할 항목 리스트
        #List = ["무신사 네이비 자켓", "에이블리 빨간 목도리", "여성용 검정 손목시계", "힙한 모자"]
        # 반복문을 통해 각 양복을 검색하고, 결과를 2개씩 출력
        search_results = search_naver_shopping(answer)
        for item, results in search_results.items():
            st.write(f'\n<{item}>')
            
            # 두 개씩 그룹화하여 표시
            for i in range(0, len(results), 2):
                cols = st.columns(2)  # 한 줄에 2개의 컬럼 생성
                
                for j, col in enumerate(cols):
                    if i + j < len(results):  # 결과가 남아있는 경우만 표시
                        result = results[i + j]
                        
                        with col:
                            st.write(f"{i + j + 1}. {result['title']}")
                            st.write(f"    링크: {result['link']}")
                            
                            # 이미지 추가
                            if 'image' in result:
                                st.image(result['image'], caption=result['title'], use_column_width=True)
