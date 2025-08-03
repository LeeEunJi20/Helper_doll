import speech_recognition as sr
import pandas as pd
from konlpy.tag import Okt
from fuzzywuzzy import fuzz
import random

def remove_unnecessary_words(text):
# 제거할 단어 목록
unnecessary_words = ['은', '는', '이', '가', '을', '를', '와', '과', '에서']
for word in unnecessary_words:
text = text.replace(word, '')
return text

recognizer = sr.Recognizer()

with sr.Microphone() as source:
print("말씀하세요...")
recognizer.adjust_for_ambient_noise(source)  # 마이크 주변 환경 소음을 조절합니다.
audio = recognizer.listen(source)  # 마이크로부터 입력을 받습니다.

recognized_text = recognizer.recognize_google(audio, language='ko-KR')
#print("인식된 텍스트: " + recognized_text)

okt = Okt()
morphs = okt.morphs(recognized_text)
filtered_morphs = [word for word in morphs if word not in ['은', '는', '이', '가', '을', '를', '와', '과', '에서']]
#print("형태소 분석 결과:", filtered_morphs)

matched_words = []  # 일치하는 단어를 저장할 리스트 초기화

sw = pd.read_excel('유사말.xlsx')
for index, row in sw.iterrows():
second_column_value = row.iloc[1]
for morph in filtered_morphs:
similarity = fuzz.partial_ratio(morph, second_column_value)
if similarity >= 70:
first_column_value = row.iloc[0]
matched_words.append(first_column_value)
break

matched_words_str = ', '.join(set(matched_words))
print("일치하는 단어들:", matched_words_str)
matched_words = list(set(matched_words_str.split(', ')))

matched_words = list(set(matched_words_str.split(', ')))

dl = pd.read_excel('질병리스트.xlsx')

highest_similarity = 0
best_matched_disease = None

for index, row in dl.iterrows():
disease_name = row.iloc[0]
for word in matched_words:
similarity = fuzz.partial_ratio(word, row.iloc[1])
if similarity >= 90 and similarity > highest_similarity:
highest_similarity = similarity
best_matched_disease = disease_name

if best_matched_disease:
print("가장 유사도가 높은 질병명:", best_matched_disease)
else:
print("일치하는 질병이 없습니다.")

hl = pd.read_excel('병원리스트.xlsx')

selected_rows = []

for index, row in hl.iterrows():
# 다섯 번째 칸의 값
fifth_cell_value = row.iloc[4]

# 다섯 번째 칸의 값과 유사도를 비교합니다.
similarity_fifth = fuzz.partial_ratio(best_matched_disease, fifth_cell_value)

# 유사도가 일정 수준 이상인 경우 해당 행을 리스트에 추가합니다.
if similarity_fifth >= 80:
    selected_rows.append(row)


random_row = random.choice(selected_rows)

first_cell_value = random_row.iloc[0]
second_cell_value = random_row.iloc[1]
#print("첫 번째 칸의 값:", first_cell_value)
#print("두 번째 칸의 값:", second_cell_value)

extracted_data = [best_matched_disease, first_cell_value, second_cell_value]

data_string = ','.join(extracted_data)

with open("extracted_data.txt", "w") as text_file:
text_file.write(data_string)
print("추출된 데이터가 extracted_data.txt 파일로 저장되었습니다.")
