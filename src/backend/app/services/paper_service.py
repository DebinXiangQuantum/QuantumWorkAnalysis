from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Dict, Any, Optional
from ..models import Paper
from .bib_parser import BibParser
from .ai_analyzer import AIAnalyzer

class PaperService:
    """论文服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.bib_parser = BibParser()
        self.ai_analyzer = AIAnalyzer()
    
    def import_from_bib_file(self, file_path: str) -> Dict[str, Any]:
        """从BibTeX文件导入论文"""
        try:
            # 解析BibTeX文件
            papers_data = self.bib_parser.parse_file(file_path)
            
            imported_count = 0
            skipped_count = 0
            errors = []
            
            for paper_data in papers_data:
                try:
                    # 检查是否已存在
                    existing_paper = self.db.query(Paper).filter(
                        Paper.bib_key == paper_data['bib_key']
                    ).first()
                    
                    if existing_paper:
                        skipped_count += 1
                        continue
                    
                    # 创建新论文记录
                    paper = Paper(**paper_data)
                    self.db.add(paper)
                    self.db.commit()
                    
                    imported_count += 1
                    
                except Exception as e:
                    errors.append(f"导入论文 {paper_data.get('bib_key', 'unknown')} 失败: {str(e)}")
                    self.db.rollback()
            
            return {
                'success': True,
                'imported_count': imported_count,
                'skipped_count': skipped_count,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'imported_count': 0,
                'skipped_count': 0,
                'errors': []
            }
    
    def import_from_bib_string(self, bib_string: str) -> Dict[str, Any]:
        """从BibTeX字符串导入论文"""
        try:
            print(f"PaperService: 开始导入BibTeX字符串，长度: {len(bib_string)}")
            
            # 解析BibTeX字符串
            papers_data = self.bib_parser.parse_string(bib_string)
            print(f"PaperService: 解析得到 {len(papers_data)} 篇论文数据")
            
            imported_count = 0
            skipped_count = 0
            errors = []
            
            for i, paper_data in enumerate(papers_data):
                try:
                    print(f"PaperService: 处理第 {i+1} 篇论文: {paper_data.get('bib_key')}")
                    
                    # 检查是否已存在
                    existing_paper = self.db.query(Paper).filter(
                        Paper.bib_key == paper_data['bib_key']
                    ).first()
                    
                    if existing_paper:
                        print(f"PaperService: 论文 {paper_data['bib_key']} 已存在，跳过")
                        skipped_count += 1
                        continue
                    
                    # 创建新论文记录
                    print(f"PaperService: 创建新论文记录: {paper_data['bib_key']}")
                    paper = Paper(**paper_data)
                    self.db.add(paper)
                    self.db.commit()
                    
                    imported_count += 1
                    print(f"PaperService: 成功导入论文: {paper_data['bib_key']}")
                    
                except Exception as e:
                    error_msg = f"导入论文 {paper_data.get('bib_key', 'unknown')} 失败: {str(e)}"
                    print(f"PaperService: {error_msg}")
                    errors.append(error_msg)
                    self.db.rollback()
                    import traceback
                    traceback.print_exc()
            
            result = {
                'success': True,
                'imported_count': imported_count,
                'skipped_count': skipped_count,
                'errors': errors
            }
            print(f"PaperService: 导入完成 - {result}")
            return result
            
        except Exception as e:
            error_msg = str(e)
            print(f"PaperService: 导入失败 - {error_msg}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': error_msg,
                'imported_count': 0,
                'skipped_count': 0,
                'errors': []
            }
    
    def analyze_papers_with_ai(self, paper_ids: Optional[List[int]] = None) -> Dict[str, Any]:
        """使用AI分析论文"""
        try:
            # 获取待分析的论文
            if paper_ids:
                papers = self.db.query(Paper).filter(Paper.id.in_(paper_ids)).all()
            else:
                papers = self.db.query(Paper).filter(Paper.ai_analyzed == False).all()
            
            if not papers:
                return {
                    'success': True,
                    'analyzed_count': 0,
                    'errors': []
                }
            
            analyzed_count = 0
            errors = []
            
            for paper in papers:
                try:
                    # 准备论文数据
                    paper_data = {
                        'title': paper.title,
                        'abstract': paper.abstract,
                        'keywords': paper.keywords or []
                    }
                    
                    # AI分析
                    analysis_result = self.ai_analyzer.analyze_paper(paper_data)
                    
                    # 更新论文记录
                    paper.hardware_tags = analysis_result.get('hardware_tags', [])
                    paper.architecture_tags = analysis_result.get('architecture_tags', [])
                    paper.era_tags = analysis_result.get('era_tags', [])
                    paper.simulation_tags = analysis_result.get('simulation_tags', [])
                    paper.other_tags = analysis_result.get('other_tags', [])
                    paper.main_contribution = analysis_result.get('main_contribution', '')
                    paper.limitations = analysis_result.get('limitations', '')
                    paper.research_gaps = analysis_result.get('research_gaps', [])
                    paper.novelty_score = analysis_result.get('novelty_score', '')
                    paper.ai_analyzed = True
                    
                    self.db.commit()
                    analyzed_count += 1
                    
                except Exception as e:
                    errors.append(f"分析论文 {paper.id} 失败: {str(e)}")
                    self.db.rollback()
            
            return {
                'success': True,
                'analyzed_count': analyzed_count,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'analyzed_count': 0,
                'errors': []
            }
    
    def get_papers(self, 
                   skip: int = 0, 
                   limit: int = 100,
                   search: Optional[str] = None,
                   hardware_tags: Optional[List[str]] = None,
                   architecture_tags: Optional[List[str]] = None,
                   era_tags: Optional[List[str]] = None,
                   simulation_tags: Optional[List[str]] = None,
                   other_tags: Optional[List[str]] = None,
                   has_ai_analysis: Optional[bool] = None) -> List[Paper]:
        """获取论文列表（支持筛选）"""
        
        query = self.db.query(Paper)
        
        # 搜索过滤
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Paper.title.ilike(search_term),
                    Paper.abstract.ilike(search_term)
                )
            )
        
        # AI分析状态过滤
        if has_ai_analysis is not None:
            query = query.filter(Paper.ai_analyzed == has_ai_analysis)
        
        # 标签过滤
        if hardware_tags:
            for tag in hardware_tags:
                query = query.filter(Paper.hardware_tags.contains([tag]))
        
        if architecture_tags:
            for tag in architecture_tags:
                query = query.filter(Paper.architecture_tags.contains([tag]))
        
        if era_tags:
            for tag in era_tags:
                query = query.filter(Paper.era_tags.contains([tag]))
        
        if simulation_tags:
            for tag in simulation_tags:
                query = query.filter(Paper.simulation_tags.contains([tag]))
        
        if other_tags:
            for tag in other_tags:
                query = query.filter(Paper.other_tags.contains([tag]))
        
        return query.offset(skip).limit(limit).all()
    
    def get_paper_by_id(self, paper_id: int) -> Optional[Paper]:
        """根据ID获取论文"""
        return self.db.query(Paper).filter(Paper.id == paper_id).first()
    
    def update_paper(self, paper_id: int, update_data: Dict[str, Any]) -> Optional[Paper]:
        """更新论文信息"""
        paper = self.get_paper_by_id(paper_id)
        if not paper:
            return None
        
        # 更新允许的字段
        updatable_fields = [
            'personal_summary', 'user_tags', 'main_contribution',
            'limitations', 'corresponding_author', 'citation_count'
        ]
        
        for field, value in update_data.items():
            if field in updatable_fields and hasattr(paper, field):
                setattr(paper, field, value)
        
        self.db.commit()
        return paper
    
    def delete_paper(self, paper_id: int) -> bool:
        """删除论文"""
        paper = self.get_paper_by_id(paper_id)
        if not paper:
            return False
        
        self.db.delete(paper)
        self.db.commit()
        return True
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_papers = self.db.query(Paper).count()
        ai_analyzed_papers = self.db.query(Paper).filter(Paper.ai_analyzed == True).count()
        
        # 获取各维度标签统计
        hardware_stats = self._get_tag_statistics('hardware_tags')
        architecture_stats = self._get_tag_statistics('architecture_tags')
        era_stats = self._get_tag_statistics('era_tags')
        simulation_stats = self._get_tag_statistics('simulation_tags')
        other_stats = self._get_tag_statistics('other_tags')
        
        return {
            'total_papers': total_papers,
            'ai_analyzed_papers': ai_analyzed_papers,
            'ai_analysis_rate': ai_analyzed_papers / total_papers if total_papers > 0 else 0,
            'tag_statistics': {
                'hardware': hardware_stats,
                'architecture': architecture_stats,
                'era': era_stats,
                'simulation': simulation_stats,
                'other': other_stats
            }
        }
    
    def _get_tag_statistics(self, tag_field: str) -> Dict[str, int]:
        """获取标签统计"""
        papers = self.db.query(Paper).filter(
            getattr(Paper, tag_field).isnot(None)
        ).all()
        
        tag_counts = {}
        for paper in papers:
            tag = getattr(paper, tag_field) 
            if isinstance(tag, list):
                for t in tag:
                    tag_counts[t] = tag_counts.get(t, 0) + 1
            else:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        return tag_counts
    
    def get_all_tags(self) -> Dict[str, List[str]]:
        """获取所有标签"""
        return {
            'hardware_tags': list(self._get_tag_statistics('hardware_tags').keys()),
            'architecture_tags': list(self._get_tag_statistics('architecture_tags').keys()),
            'era_tags': list(self._get_tag_statistics('era_tags').keys()),
            'simulation_tags': list(self._get_tag_statistics('simulation_tags').keys()),
            'other_tags': list(self._get_tag_statistics('other_tags').keys())
        } 