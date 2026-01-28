import os
import re
import random
import time
import json
from urllib.parse import unquote, parse_qs, urlparse
import requests
from bs4 import BeautifulSoup
from sqlalchemy.orm import sessionmaker

from my.database import engine, Base
from my.models import Exercise

# 配置常量
HEADERS = {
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
    "X-Url":"/api/question/list?xd=1&chid=5&categories=263914&sel_categories=&difficult_index=&question_source=&question_type_ids=&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page=4&terms=&tree_type=categories&version_id=&joinType="
}
IMAGE_SAVE_DIR = './static/cs/'
BASE_URLS = {
    '语文': 'https://www.chujuan.cn/api/question/list?xd=1&chid=2&categories=160574&sel_categories=&difficult_index=&question_source=&question_type_ids=19&district_id=0&exam_type=&kid_num=&grade_id=&sort_field=time&filterquestion=0&is_explain=&content=&page={}&tree_type=categories&version_id=&joinType=&province=&year=&terms=11',
    # 可以添加更多科目和URL配置
}


class QuestionSpider:
    def __init__(self):
        """初始化爬虫"""
        # 创建数据库会话
        Session = sessionmaker(bind=engine)
        self.session = Session()

        # 确保图片保存目录存在
        os.makedirs(IMAGE_SAVE_DIR, exist_ok=True)

    def generate_unique_filename(self, extension=''):
        """生成唯一的文件名"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        random_str = str(random.randint(1000, 9999))
        new_filename = f"{timestamp}_{random_str}"

        if extension:
            new_filename = f"{new_filename}.{extension}"

        # 确保绝对唯一
        counter = 1
        while os.path.exists(os.path.join(IMAGE_SAVE_DIR, new_filename)):
            if extension:
                new_filename = f"{timestamp}_{random_str}_{counter}.{extension}"
            else:
                new_filename = f"{timestamp}_{random_str}_{counter}"
            counter += 1

        return new_filename

    def extract_url(self, text):
        """从文本中提取URL"""
        if not text:
            return None

        pattern = r'(https?://[\w.%+-/]+)'
        match = re.search(pattern, text)
        return match.group() if match else None

    def download_image(self, url):
        """下载图片并返回本地路径"""
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            response.raise_for_status()

            # 从URL推断文件扩展名
            extension = url.split('.')[-1].split('?')[0]
            if len(extension) > 5:  # 扩展名过长，使用默认
                extension = 'jpg'

            filename = self.generate_unique_filename(extension)
            filepath = os.path.join(IMAGE_SAVE_DIR, filename)

            with open(filepath, 'wb') as f:
                f.write(response.content)

            return filepath
        except Exception as e:
            print(f"下载图片失败: {url}, 错误: {e}")
            return None

    def replace_remote_urls(self, text):
        """替换文本中的远程URL为本地路径"""
        if not text:
            return text

        pattern = r'(https?://[\w.%+-/]+)'

        def replace_match(match):
            url = match.group()
            local_path = self.download_image(url)
            return local_path if local_path else url

        return re.sub(pattern, replace_match, text)

    def decode_mathml_img(self, html):
        """解码MathML图片标签"""
        if not html:
            return html

        pattern = re.compile(
            r'<img\s+class="mathml"\s+src="([^"]+)"[^>]*>',
            flags=re.IGNORECASE
        )

        def replace_match(match):
            src = match.group(1)
            parsed = urlparse(src)
            params = parse_qs(parsed.query)

            if 'mml' in params:
                try:
                    mathml = unquote(params['mml'][0])
                    return mathml
                except:
                    return match.group(0)
            return match.group(0)

        return pattern.sub(replace_match, html)

    def format_answer_options(self, answers_dict):
        """格式化答案选项"""
        if not answers_dict:
            return ''

        try:
            # 如果已经是字典，直接处理
            if isinstance(answers_dict, dict):
                formatted = []
                for key, value in sorted(answers_dict.items()):
                    formatted.append(f"{key}:{value}")
                return ','.join(formatted)

            # 如果是字符串，尝试解析
            elif isinstance(answers_dict, str):
                # 移除多余的符号
                cleaned = answers_dict.strip("{}'\"")
                # 简化处理
                cleaned = cleaned.replace("', '", ",")
                cleaned = cleaned.replace("': '", ":")
                cleaned = cleaned.replace("':\"", ":")
                cleaned = cleaned.replace("\": '", ":")
                return cleaned
        except Exception as e:
            print(f"格式化答案失败: {e}")

        return str(answers_dict)

    def fetch_page(self, url, page_num):
        """获取单个页面的数据"""
        try:
            time.sleep(random.uniform(1, 5))  # 随机延迟，避免被封
            print(f"正在爬取第 {page_num} 页...")

            response = requests.get(url.format(page_num), headers=HEADERS, timeout=30)
            response.raise_for_status()

            data = response.json()
            return data.get("data", {}).get("questions", [])
        except Exception as e:
            print(f"获取第 {page_num} 页失败: {e}")
            return []

    def process_question(self, question_data):
        """处理单个题目"""
        exercise = {}

        # 处理题目文本
        question_text = question_data.get("question_text", "")
        if question_text:
            # 替换远程图片URL
            question_text = self.replace_remote_urls(question_text)
            # 解码MathML
            question_text = self.decode_mathml_img(question_text)

        exercise['question'] = question_text

        # 处理答案选项
        answers = question_data.get("options", {})
        if answers:
            answers_str = self.format_answer_options(answers)
            answers_str = self.replace_remote_urls(answers_str)
            answers_str = self.decode_mathml_img(answers_str)
            exercise['answer'] = answers_str
        else:
            exercise['answer'] = ''

        # 设置其他字段
        exercise['count'] = 1
        exercise['false_count'] = 0
        exercise['grade'] = 6  # 六年级
        exercise['subject'] = '语文'
        exercise['semester'] = 1

        return exercise

    def crawl(self, subject='语文', start_page=1, end_page=5):
        """主爬取函数"""
        if subject not in BASE_URLS:
            print(f"不支持的主题: {subject}")
            return

        base_url = BASE_URLS[subject]

        for page in range(start_page, end_page + 1):
            questions = self.fetch_page(base_url, page)

            if not questions:
                print(f"第 {page} 页没有数据")
                continue

            print(f"第 {page} 页找到 {len(questions)} 个题目")

            for i, question_data in enumerate(questions):
                try:
                    print(f"处理第 {page} 页第 {i + 1} 个题目...")
                    exercise = self.process_question(question_data)

                    # 保存到数据库
                    db_exercise = Exercise(**exercise)
                    self.session.add(db_exercise)

                    # 每10个题目提交一次
                    if i % 10 == 0:
                        self.session.commit()

                except Exception as e:
                    print(f"处理题目失败: {e}")
                    self.session.rollback()
                    continue

            # 提交剩余的数据
            self.session.commit()
            print(f"第 {page} 页处理完成")

    def close(self):
        """关闭数据库连接"""
        self.session.close()


def main():
    """主函数"""
    spider = QuestionSpider()

    try:
        # 爬取语文题目，第1到5页
        spider.crawl(subject='语文', start_page=1, end_page=5)
        print("爬取完成！")
    except KeyboardInterrupt:
        print("用户中断爬取")
    except Exception as e:
        print(f"爬取过程中发生错误: {e}")
    finally:
        spider.close()


if __name__ == "__main__":
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    main()