import requests
from config import Config
import streamlit as st

def search_naver_shopping(items):
    header_params = {
        "X-Naver-Client-Id": Config.NAVER_CLIENT_ID, 
        "X-Naver-Client-Secret": Config.NAVER_CLIENT_SECRET
    }
    
    results = {}
    for item in items:
        print("item: ", item)
        # 각 아이템을 query에 넣어서 요청 URL 생성
        naver_open_api = f'https://openapi.naver.com/v1/search/shop.json?query={item}&display=2'
        
        # 헤더 설정
        res = requests.get(naver_open_api, headers=header_params)
        
        # 요청 성공 여부 확인
        if res.status_code == 200:
            data = res.json()
            results[item] = [
                {
                    # <b> 태그 제거
                    "title": result['title'].replace("<b>", "").replace("<b>", ""),
                    "link": result['link'],
                    "image": result['image']
                }
                for result in data['items']
            ]
        else:
            st.warning(f"Error Code: {res.status_code} - 검색어: {item}")
            
    return results           
            