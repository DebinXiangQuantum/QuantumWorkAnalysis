import bibtexparser
from bibtexparser.bparser import BibTexParser
from bibtexparser.customization import convert_to_unicode
from typing import List, Dict, Any
import re

class BibParser:
    """BibTeX文件解析器"""
    
    def __init__(self):
        self.parser = BibTexParser()
        self.parser.customization = convert_to_unicode
        self.parser.ignore_nonstandard_types = False
    
    def parse_file(self, file_path: str) -> List[Dict[str, Any]]:
        """解析BibTeX文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as bibtex_file:
                bib_database = bibtexparser.load(bibtex_file, self.parser)
            
            papers = []
            for entry in bib_database.entries:
                paper_data = self._process_entry(entry)
                if paper_data:
                    papers.append(paper_data)
            
            return papers
        except Exception as e:
            raise Exception(f"解析BibTeX文件失败: {str(e)}")
    
    def parse_string(self, bib_string: str) -> List[Dict[str, Any]]:
        """解析BibTeX字符串"""
        try:
            print(f"开始解析BibTeX字符串，长度: {len(bib_string)}")
            
            # 清理输入字符串
            bib_string = bib_string.strip()
            if not bib_string:
                print("BibTeX字符串为空")
                return []
            
            print(f"字符串开头: {bib_string[:100]}...")
            
            bib_database = bibtexparser.loads(bib_string, self.parser)
            print(f"解析得到 {len(bib_database.entries)} 个条目")
            
            papers = []
            for i, entry in enumerate(bib_database.entries):
                print(f"处理第 {i+1} 个条目: {entry.get('ID', 'unknown')}")
                paper_data = self._process_entry(entry)
                if paper_data:
                    papers.append(paper_data)
                    print(f"成功处理条目: {paper_data.get('title', 'No title')[:50]}")
                else:
                    print(f"跳过条目: {entry.get('ID', 'unknown')}")
            
            print(f"最终解析得到 {len(papers)} 篇论文")
            return papers
        except Exception as e:
            print(f"解析BibTeX字符串失败: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"解析BibTeX字符串失败: {str(e)}")
    
    def _process_entry(self, entry: Dict[str, str]) -> Dict[str, Any]:
        """处理单个bib条目"""
        try:
            print(f"处理条目详情: ID={entry.get('ID')}, TYPE={entry.get('ENTRYTYPE')}")
            
            # 检查必要字段
            if not entry.get('ID'):
                print("条目缺少ID字段，跳过")
                return None
            
            if not entry.get('title'):
                print(f"条目 {entry.get('ID')} 缺少title字段，跳过")
                return None
            
            # 基础信息
            paper_data = {
                'bib_key': entry.get('ID', ''),
                'entry_type': entry.get('ENTRYTYPE', ''),
                'title': self._clean_text(entry.get('title', '')),
                'abstract': self._clean_text(entry.get('abstract', '')),
                'journal': entry.get('journal', entry.get('booktitle', '')),
                'publication_date': self._extract_year(entry),
                'doi': entry.get('doi', ''),
                'authors': self._parse_authors(entry.get('author', '')),
                'keywords': self._parse_keywords(entry.get('keywords', '')),
                'institutions': [],
                'corresponding_author': None,
                # 初始化坐标系统字段
                'hardware_tags': [],
                'architecture_tags': [],
                'era_tags': [],
                'simulation_tags': [],
                'other_tags': [],
                # 初始化AI分析字段
                'main_contribution': None,
                'limitations': None,
                'research_gaps': [],
                'novelty_score': None,
                # 元数据
                'has_open_source': False,
                'github_url': None,
                'citation_count': 0,
                'personal_summary': None,
                'user_tags': [],
                'ai_analyzed': False
            }
            
            # 尝试从URL字段提取GitHub链接
            url = entry.get('url', '')
            if 'github.com' in url.lower():
                paper_data['github_url'] = url
                paper_data['has_open_source'] = True
            
            print(f"成功处理条目: {paper_data['bib_key']} - {paper_data['title'][:50]}")
            return paper_data
            
        except Exception as e:
            print(f"处理bib条目失败 {entry.get('ID', 'unknown')}: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def _clean_text(self, text: str) -> str:
        """清理文本，移除LaTeX命令等"""
        if not text:
            return ""
        
        # 移除花括号
        text = re.sub(r'[{}]', '', text)
        # 移除LaTeX命令
        text = re.sub(r'\\[a-zA-Z]+\s*', '', text)
        # 标准化空白字符
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _extract_year(self, entry: Dict[str, str]) -> str:
        """提取发表年份"""
        year = entry.get('year', '')
        if year:
            return year
        
        # 尝试从date字段提取
        date = entry.get('date', '')
        if date:
            year_match = re.search(r'\d{4}', date)
            if year_match:
                return year_match.group()
        
        return ""
    
    def _parse_authors(self, author_string: str) -> List[str]:
        """解析作者列表"""
        if not author_string:
            return []
        
        # 清理文本
        author_string = self._clean_text(author_string)
        
        # 分割作者（处理不同的分隔符）
        authors = []
        if ' and ' in author_string:
            authors = author_string.split(' and ')
        elif ', ' in author_string:
            authors = author_string.split(', ')
        else:
            authors = [author_string]
        
        # 清理每个作者名
        cleaned_authors = []
        for author in authors:
            author = author.strip()
            if author:
                cleaned_authors.append(author)
        
        return cleaned_authors
    
    def _parse_keywords(self, keywords_string: str) -> List[str]:
        """解析关键词列表"""
        if not keywords_string:
            return []
        
        keywords = []
        # 尝试不同的分隔符
        for separator in [';', ',', '|']:
            if separator in keywords_string:
                keywords = keywords_string.split(separator)
                break
        else:
            keywords = [keywords_string]
        
        # 清理关键词
        cleaned_keywords = []
        for keyword in keywords:
            keyword = self._clean_text(keyword).strip()
            if keyword:
                cleaned_keywords.append(keyword)
        
        return cleaned_keywords 