import openai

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
            model="gpt-4o",
            messages=self.gpt_standard_messages,
            temperature=0.8  # 원하는 temperature 값으로 설정 (기본값은 0.8)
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
    
    
'''    
request2 = "성별: 여자, 나이: 16, 날짜: 8/15, 지역: 제주도, 목적: 수학여행, 원하는 스타일: "

question1 = "아우터: 아침과 저녁의 쌀쌀함을 대비해 네이비나 그레이 색상의 얇은 재킷이나 가디건을 착용하세요. 하의: 다크 블루나 차콜 그레이 색상의 슬림 핏 청바지나 면바지를 선택하여 깔끔한 인상을 줄 수 있습니다. 신발: 브라운이나 블랙 색상의 로퍼나 스니커즈로 편안하면서도 세련된 느낌을 연출하세요. 액세서리: 심플한 디자인의 손목시계나 가죽 벨트로 포인트를 주면 전체적인 스타일을 완성할 수 있습니다."
question2 = "아우터: 얇은 가디건이나 린넨 셔츠를 챙겨 실내에서 에어컨 바람을 막아주는 용도로 사용해 보세요. 화이트나 라이트 베이지 색상이 무난하게 어울립니다. 상의: 통기성 좋은 면 소재의 반팔 티셔츠나 민소매 티셔츠를 추천합니다. 밝은 컬러나 파스텔 색상이 여름과 잘 어울리며, 화사한 인상을 줄 수 있습니다. 하의: 편안한 착용감을 위해 린넨 반바지나 통이 넓은 슬랙스를 선택해 주세요. 라이트 그레이, 민트색 같은 시원한 색상이 좋습니다. 신발: 장시간 걷기 편한 스니커즈나 스포츠 샌들을 추천합니다. 활동이 많으므로 발에 무리가 가지 않도록 쿠션감이 좋은 신발을 선택하세요. 액세서리: 자외선 차단을 위해 버킷햇이나 캡 모자를 착용하고, 작은 크로스백을 들어 간단한 소지품을 휴대하면 편리합니다."
question3 = "아우터: 가볍고 편안한 카키색 야상 재킷이나 얇은 청재킷을 추천드립니다. 이동 시에는 쉽게 벗어 휴대할 수 있어 실용적입니다. 상의: 화사한 봄 느낌을 살리기 위해 밝은 컬러의 폴로 셔츠나 면 티셔츠를 선택해 보세요. 화이트, 베이지, 혹은 파스텔 색상이 좋습니다. 하의: 베이지색이나 네이비색의 면바지나 치노 팬츠로 캐주얼하면서도 단정한 인상을 줄 수 있습니다. 신발: 장시간 걸어도 편안한 스니커즈나 로우컷 운동화를 추천합니다. 화이트나 베이지 톤이 상의와 잘 어울립니다. 액세서리: 캡 모자나 심플한 손목시계로 실용성을 더하고, 작은 백팩이나 크로스백을 매치해 나들이의 편리함을 살려 보세요."
question4 = "아우터: 베이지나 크림 색상의 트렌치코트나 얇은 울 코트를 선택해 우아한 분위기를 더해 보세요. 코트 길이는 무릎 아래로 내려오는 스타일이 고급스러운 느낌을 줍니다. 상의: 실크나 새틴 소재의 블라우스를 추천합니다. 색상은 파스텔 톤이나 크림 색상으로 고급스러움을 강조할 수 있습니다. 하의: 톤을 맞춘 슬랙스나 A라인 스커트로 차분하고 단정한 인상을 줄 수 있도록 하세요. 네이비나 다크 브라운 색상이 적당합니다. 신발: 낮은 굽의 로퍼나 클래식한 펌프스를 추천드립니다. 베이지나 카멜 색상이 전체적인 코디와 잘 어울립니다. 액세서리: 진주 목걸이나 심플한 골드 귀걸이로 마무리해 포인트를 주면 더욱 우아해 보일 것입니다. 작은 클러치백을 추가해 가벼운 포인트를 주는 것도 좋습니다."
question5 = "    1. 부산은 11월 2일 아침 최저 기온 12도, 낮 최고 기온 20도로 온화한 편이지만, 바닷바람이 있어 쌀쌀함을 느낄 수 있습니다.  2.  - 아우터: 베이지나 크림 색상의 트렌치코트나 얇은 울 코트를 선택해 우아한 분위기를 더해 보세요. 코트 길이는 무릎 아래로 내려오는 스타일이 고급스러운 느낌을 줍니다. - 상의: 실크나 새틴 소재의 블라우스를 추천합니다. 색상은 파스텔 톤이나 크림 색상으로 고급스러움을 강조할 수 있습니다. - 하의: 톤을 맞춘 슬랙스나 A라인 스커트로 차분하고 단정한 인상을 줄 수 있도록 하세요. 네이비나 다크 브라운 색상이 적당합니다. - 신발: 낮은 굽의 로퍼나 클래식한 펌프스를 추천드립니다. 베이지나 카멜 색상이 전체적인 코디와 잘 어울립니다. - 액세서리: 진주 목걸이나 심플한 골드 귀걸이로 마무리해 포인트를 주면 더욱 우아해 보일 것입니다. 작은 클러치백을 추가해 가벼운 포인트를 주는 것도 좋습니다.  3. 아침과 저녁에는 트렌치코트로 보온을 유지하고, 낮에는 블라우스와 슬랙스(또는 스커트)만으로 가볍게 스타일링해 우아함을 살리세요."
question6 = "    1.    11월 2일 서울의 날씨는 아침 최저 기온 10도, 낮 최고 기온 23도로 예상되며, 약간 흐리고 쾌적한 날씨가 예상됩니다. 2. - 아우터: 아침과 저녁의 쌀쌀함을 대비해 네이비나 그레이 색상의 얇은 재킷이나 가디건을 착용하세요.- 하의: 다크 블루나 차콜 그레이 색상의 슬림 핏 청바지나 면바지를 선택하여 깔끔한 인상을 줄 수 있습니다.- 신발: 브라운이나 블랙 색상의 로퍼나 스니커즈로 편안하면서도 세련된 느낌을 연출하세요.- 액세서리: 심플한 디자인의 손목시계나 가죽 벨트로 포인트를 주면 전체적인 스타일을 완성할 수 있습니다. 3. 아침에는 아우터를 착용해 보온을 유지하고, 낮에는 셔츠만으로 가볍게 스타일링하세요. 소매를 걷어 캐주얼한 느낌을 더할 수 있으며, 저녁에는 다시 아우터를 착용해 쌀쌀함에 대비하세요. 이러한 조합은 데이트에 적합한 세련되고 단정한 이미지를 연출할 수 있습니다."
'''