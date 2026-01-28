import os
import re
import random
import time
import urllib.parse
from urllib.parse import unquote, parse_qs, urlparse
import json

from my.database import engine, Base
from my.models import Exercise
import requests  # 导入requests包
from bs4 import BeautifulSoup

from sqlalchemy.orm import sessionmaker


Base.metadata.create_all(bind=engine)

# engine是2.2中创建的连接
Session = sessionmaker(bind=engine)

# 创建Session类实例
session = Session()




def get_img(src):#爬取图片
    response = requests.get(src)
    #filename = src.split('/')[-1]
    with open(os.path.join('./static/cs/', filename), 'wb') as f:
        f.write(response.content)
        f.close()
    return filename
def get_url(text):#获取图片地址
    pattern = r'(https?://[\w.%+-/]+)'
    url=re.search(pattern,text)
    try:
        return(url.group())
    except:
        pass
def re_url(text):#更新图片地址
    pattern = r'(https?://[\w.%+-/]+)'
    try:
      src = re.search(pattern, text).group()
      #filename = src.split('/')[-1]
      path='./static/cs/'+filename
      url=re.sub(pattern,path,text)
      return url
    except:
        pass

def generate_unique_filename( directory='.'):
    """生成基于时间戳和随机数的唯一文件名"""
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    random_str = str(random.randint(1000, 9999))
    new_filename = f"{timestamp}_{random_str}"

    # 确保绝对唯一
    counter = 1
    while os.path.exists(os.path.join(directory, new_filename)):
        new_filename = f"{timestamp}_{random_str}_{counter}"
        counter += 1

    return new_filename


def decode_mathml_img(html):
    """
    将HTML中class="mathml"的img标签替换为解码后的MathML标签x
    参数格式示例：src="./xxx?mml=%3Cmath%20...%3E"
    """
    # 匹配所有class="mathml"的img标签
    pattern = re.compile(
        r'<img\s+class="mathml"\s+src="([^"]+)"[^>]*>',
        flags=re.IGNORECASE
    )

    def replace_match(match):
        # 提取src属性内容
        src = match.group(1)

        # 解析URL参数
        parsed = urlparse(src)
        params = parse_qs(parsed.query)

        # 获取mml参数并解码
        if 'mml' in params:
            mathml = unquote(params['mml'][0])
            return mathml
        return match.group(0)  # 如果没有mml参数保持原样

    return pattern.sub(replace_match, html)


headers = {
    "authority":"www.chujuan.cn",
    "method":"GET",
    "path":"/api/question/list?xd=1&chid=5&categories=263914&sel_categories=&difficult_index=&question_source=&question_type_ids=&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page=4&terms=&tree_type=categories&version_id=&joinType=",
    "scheme":"https",
    "Accept":"application/json, text/javascript, */*; q=0.01",
    "Accept-Encoding":"gzip, deflate, br",
    "Accept-Language":"zh-CN,zh;q=0.9",
    "Cookie":"macId1=mk0hy2io9e37d325e0; PHPSESSID=21hf6s5ptq4fkhovm8kbhr2fu0; chid=31b22e2e6b8844ac5829123416147b75075143f3d0700100685ad39a60e21ac7a%3A2%3A%7Bi%3A0%3Bs%3A4%3A%22chid%22%3Bi%3A1%3Bs%3A1%3A%225%22%3B%7D; xd=ff8cc2c663e498cf1fffa3d89aaa8ae9f68a128de39a6036c46ec0a0ff0b9459a%3A2%3A%7Bi%3A0%3Bs%3A2%3A%22xd%22%3Bi%3A1%3Bs%3A1%3A%221%22%3B%7D; global_xd_chid=%7B%22xd%22%3A%221%22%2C%22chid%22%3A%225%22%7D; _csrf=5efebd71f1b9a6774c35cfd4262f5bc6372236916d9fb86bc28ba9243e09fb7fa%3A2%3A%7Bi%3A0%3Bs%3A5%3A%22_csrf%22%3Bi%3A1%3Bs%3A32%3A%22qka-4EpZbZNCECKxgnKclXkimJyqV6RN%22%3B%7D; _ACTIVE_BASKET_OPTION=; Hm_lvt_7c883648bf8afa969f5d094927d16816=1767577401,1767596300; Hm_lpvt_7c883648bf8afa969f5d094927d16816=1767596300; HMACCOUNT=BF8849CA466B91FA; Hm_lvt_af68ec8a15ac6e2eaa6fd5593074224e=1767577401,1767596300; Hm_lpvt_af68ec8a15ac6e2eaa6fd5593074224e=1767596300; Hm_lvt_6de0a5b2c05e49d1c850edca0c13051f=1767577401,1767596300; Hm_lpvt_6de0a5b2c05e49d1c850edca0c13051f=1767596300",
    "Referer":"https://www.chujuan.cn/question?tree_type=categories&xd=1&chid=5&version_id=167556&grade_id=263914&categories=263914&district_id=0",
    "Sec-Ch-Ua":'Not)A;Brand";v="24", "Chromium";v="116"',
    "Sec-Ch-Ua-Mobile":"?0",
    "Sec-Ch-Ua-Platform":"Windows",
    "Sec-Fetch-Dest":"empty",
    "Sec-Fetch-Mode":"cors",
    "Sec-Fetch-Site":"same-origin",
    "User-Agent":"Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.5845.97 Safari/537.36 Core/1.116.489.400 QQBrowser/13.7.6351.400",
    "X-Iv":"pf78f1e97z90pd9jgy679b",
    "X-Mac":"mk0hy2io9e37d325e0|f28427577976b1b6f433246f69592a7f|30de25ae",
    "X-Ott":"b9bed4c99dfbf4d0fed36e51b8be3c92",
    "X-Requested-With":"XMLHttpRequest",
    "X-Ts":"1767596364265",
    "X-Url":"/api/question/list?xd=1&chid=5&categories="}
for n in range(1, 6):
    i=random.randint(1,33)
    print(i)
    time.sleep(i)
    #url="https://www.chujuan.cn/question?tree_type=categories&xd=1&chid=5&version_id=167556&grade_id=263914&categories=263914&district_id=0"
    #url =  'https://www.chujuan.cn/api/question/list?xd=1&chid=2&categories=160574&sel_categories=&difficult_index=&question_source=&question_type_ids=19&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page='+str(n)+'&tree_type=categories&version_id=&joinType=&province=&year=&terms=11'#六年级上语文
    #url = 'https://www.chujuan.cn/api/question/list?xd=1&chid=3&categories=102995&sel_categories=102995&knowledges%5B%5D=27070&knowledges%5B%5D=27072&difficult_index=&question_source=&question_type_ids=1&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page'+str(n)+'&tree_type=category&joinType=&province=&year=&version_id=&terms=10'
    #url =  'https://www.chujuan.cn/api/question/list?xd=1&chid=5&categories=196968&sel_categories=&difficult_index=&question_source=&question_type_ids=1&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page='+str(n)+'&tree_type=category&joinType=&province=&year=&version_id=&terms=8'#四年级单选
    #url =  'https://www.chujuan.cn/api/question/list?xd=1&chid=5&categories=196968&sel_categories=&difficult_index=&question_source=&question_type_ids=3&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page='+str(n)+'&terms=&tree_type=category&joinType=&version_id='                  #四年级判断
    #url = 'https://www.chujuan.cn/api/question/list?xd=2&chid=3&categories=264175&sel_categories=&difficult_index=&question_source=5&question_type_ids=1&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page='+str(n)+'&terms=&tree_type=category&joinType=&version_id='
    #url  = 'https://www.chujuan.cn/api/question/list?xd=1&chid=5&categories=204408&sel_categories=&difficult_index=&question_source=&question_type_ids=1&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page='+str(n)+'&tree_type=category&joinType=&province=&year=&version_id=&terms=9'
    strhtml = requests.get(url,headers=headers)  # Get方式获取网页数据
    print(strhtml.text)
    questions = strhtml.json()["data"]["questions"]
    print(questions)
    for question in questions:
       exercise= {}
       url=get_url(question["question_text"])
       if url:
            name0=generate_unique_filename()
            name1=url.split('.')[-1]
            filename=f"{name0}{'.'}{name1}"
            get_img(url)
            exercise['question']=re_url(question["question_text"])
            exercise['question']=decode_mathml_img(exercise['question'])
       else:
           exercise['question']=question["question_text"]

       answers=question["options"]
       if answers:
         for key in answers.keys():
             value = answers[key]
             url=get_url(value)
             if url:
               name0 = generate_unique_filename()
               name1 = url.split('.')[-1]
               filename = f"{name0}{'.'}{name1}"
               get_img(url)
               answers[key] = re_url(value)
       answers = decode_mathml_img(str(answers))
       print(answers)
       answers = re.sub(r"({')",'', answers)
       answers = re.sub(r"(': ')", ':', answers)
       answers = re.sub(r"(', ')", ',', answers)
       answers = re.sub(r"('})", '', answers)

       exercise['answer']=answers
       exercise['count'] = 1
       exercise['false_count'] = 1
       exercise['grade']=5
       exercise['subject'] = '科学'
       exercise['semester'] = 1
       session.add(Exercise(**exercise))

       session.commit()