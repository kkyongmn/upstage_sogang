import streamlit as st
import openai
from googletrans import Translator
import requests
from weather import get_weather
from chatbot_module import chatbot
from few_shot_ex import few_shot_examples
from config import Config
from naver_search import search_naver_shopping

# Translator 객체 생성
translator = Translator()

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

        {few_shot_examples}

        ** 사용자 질문 **
        - 성별: {gender}
        - 나이: {age_group}
        - 날짜: {date}
        - 지역: {location}
        - 목적: {purpose}
        - 원하는 스타일: {style_preference}
        - 기타 사항: {additional_notes}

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
        
        # 1안
        # user_prompt2 = f"""
        # You are an assistant specialized in fashion analysis. Given a text description, your task is to extract and list any clothing items mentioned along with their colors. Specifically, identify and list:

        # 1. **Clothing Type**: For example, items like jacket, jeans, shoes, or accessories.
        # 2. **Color**: The color associated with each clothing item, such as navy, grey, black, etc.

        # Please format the output as follows:
        # - **Item**: [Type] - [Color]
        # - Ensure each category has only one item selected.
        # - If there are multiple color options for an item, select only the first color mentioned.
        # - If there is no color mentioned, indicate it as "No color specified".

        # Example output format:
        # - Item: Outwear - Jacket - Navy
        # - Item: Top - Shirts - White
        # - Item: Bottom - Jeans - Dark Blue
        # - Item: Shoes - Sneakers - Black
        # - Item: Accessories - Ball cap - No color specified

        # **input**
        # {outfit_description}

        # **output**
        # """        
        ### 2안
        user_prompt2 = f"""         
        You are an assistant specialized in fashion analysis. Given a text description, your task is to extract and list any clothing items mentioned along with their colors. Specifically, identify and list:

        1. **Clothing Type**: For example, items like jacket, pants
        2. **Color**: The color associated with each clothing item, such as navy, grey, black, etc.

        Please format the output as follows:
        - **Item**: [Category] - [Type] - [Color]
        - Ensure each category name (e.g., "Top", "Bottom") has only one item selected. If multiple items belong to the same category, choose only the first item mentioned in the list.
        - If there are multiple color options for an item, select only the first color mentioned.
        - If there is no color mentioned, indicate it as "No color specified".

        Example output format:
        - Item: Outwear - Jacket - Navy
        - Item: Top - Shirts - White
        - Item: Bottoms - Jeans - Dark Blue 

        **input**
        {outfit_description}

        **output**
        """


        
        clothes_response = openai.ChatCompletion.create(
            model="gpt-4o", 
            messages=[
                {"role": "system", "content": "You are an assistant specialized in fashion analysis. Given a text description, your task is to extract and list any clothing items mentioned along with their colors."},
                {"role": "user", "content": user_prompt2}                
            ]
        )
        summary_description = clothes_response['choices'][0]['message']['content'].strip()
        st.write(summary_description)

        # 이미지 프롬프트 생성
        # 2안
        image_prompt = (
            f"A top-down view of a neatly arranged, organized flat-lay featuring clothing items for a {gender}."
            f"Outfit details include: {summary_description} for a {gender}"
            " The layout contains exactly one item per category: one outerwear, one top, one pair of pants, one pair of shoes, and one accessory."
            " Each item is photorealistic with realistic textures, natural folds, and shadows to make it look like real clothing."
            "The items should look realistic, detailed, and true-to-life, as if they were actual clothing pieces laid out on display. "
            " Photographed in soft, diffused lighting to enhance realism."
            " The background is a neutral, matte color to avoid distractions and emphasize the details of each item."
)

# 1안
# f"Outfit details include: {summary_description}"
#             f"A top-down view of a neatly arranged flat-lay of clothing items for a {gender}"
#             f"The layout showcases one essential piece per category"
#             "Each item is highly detailed and photorealistic, with realistic textures, natural folds, and shadows that make them look like real clothing displayed on a showroom floor. "
#             "The colors are true-to-life and vibrant, creating a clean, organized look. Photographed in soft, diffused lighting to enhance realism, with a neutral, matte background that emphasizes the details of each item. "
     

        # DALL-E API 호출을 통해 이미지 생성
        image_response = openai.Image.create(
            prompt=image_prompt,
            n=1,
            size="1024x1024"
        )

        # 생성된 이미지 표시
        image_url = image_response['data'][0]['url']
        st.image(image_url, caption="추천 코디 이미지")
        
        standardMessage = "You extract important words from information about clothes in sentences beginning with 2. The structure of the paragraph is: 1. weather information, 2. description of the clothes, 3. additional comments. The data conveyed in 2. is a sentence describing a specific piece of clothing and its characteristics. The sentence is organized as part: description. The sentence contains several parts of clothing. You must answer in the form of color + adjective + article of clothing by combining a word with a characteristic corresponding to the part of clothing and an article of clothing in the sentence. The number of clothes in your answer must be the same as the number of clothes in the question. When there are multiple adjectives or clothes in a question, only one result should be written. The final answer format is Clothes Type: Combined Clothes Description. Separate each part of the garment with an enter. Answers must be written in Korean. Delete special characters except Hangul, :, and space."       
        my_chatbot = chatbot()

        my_chatbot.setStandardMessage(standardMessage)
        answer = my_chatbot.gpt_send_msg(response['choices'][0]['message']['content'])


        # 검색할 항목 리스트
        #List = ["무신사 네이비 자켓", "에이블리 빨간 목도리", "여성용 검정 손목시계", "힙한 모자"]
        # 반복문을 통해 각 항목을 검색하고, 결과를 2개씩 출력
        search_results = search_naver_shopping(answer)
        for item, results in search_results.items():
            st.write(f'\n<{item}>')
            # 각 아이템의 검색 결과를 최대 2개까지 출력   
            for index, result in enumerate(results):
                st.write(f"{index + 1}. {result['title']}")
                st.write(f"   링크: {result['link']}")


### f"- gender: {gender} - age: {age_group}  - purpose: {purpose} - style: {style_preference} - remark: {additional_notes}" 
###          f" {outfit_description}"
###            "A top-down view of a neatly arranged flat-lay of clothing items, showcasing one essential piece per category (e.g., shirt, pants, jacket, shoes, and accessories). Each item is highly detailed and photorealistic, with textures, natural folds, and shadows that make them look like real clothing displayed on a showroom floor. The colors are true-to-life and vibrant, creating a clean, organized look. Photographed in soft, diffused lighting to enhance realism, with a neutral, matte background to emphasize the details of each item."
