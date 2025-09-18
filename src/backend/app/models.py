from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON
from sqlalchemy.sql import func
from .database import Base

class Paper(Base):
    """论文模型"""
    __tablename__ = "papers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基础信息
    title = Column(String(500), nullable=False, index=True)
    authors = Column(JSON)  # 存储作者列表
    corresponding_author = Column(String(100))
    institutions = Column(JSON)  # 存储机构列表
    publication_date = Column(String(20))  # 发表时间
    journal = Column(String(200))
    doi = Column(String(100))
    abstract = Column(Text)
    keywords = Column(JSON)  # 存储关键词列表
    
    # 文献来源信息
    bib_key = Column(String(100), unique=True, index=True)  # bib文件中的key
    entry_type = Column(String(50))  # article, inproceedings, etc.
    
    # 坐标系统标签
    hardware_tags = Column(JSON)      # 量子硬件维度
    architecture_tags = Column(JSON)  # 架构层级维度
    era_tags = Column(JSON)          # 量子时代维度
    simulation_tags = Column(JSON)   # 量子线路模拟维度
    other_tags = Column(JSON)        # 其他维度
    
    # AI分析结果
    main_contribution = Column(Text)   # 主要贡献
    limitations = Column(Text)         # 存在不足
    research_gaps = Column(JSON)       # 研究空白
    novelty_score = Column(String(20)) # 创新度评分
    
    # 元数据
    has_open_source = Column(Boolean, default=False)
    github_url = Column(String(200))
    citation_count = Column(Integer, default=0)
    
    # 用户编辑内容
    personal_summary = Column(Text)    # 个人总结思考
    user_tags = Column(JSON)          # 用户自定义标签
    
    # 系统字段
    ai_analyzed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Paper(id={self.id}, title='{self.title[:50]}...')>"
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'title': self.title,
            'authors': self.authors,
            'corresponding_author': self.corresponding_author,
            'institutions': self.institutions,
            'publication_date': self.publication_date,
            'journal': self.journal,
            'doi': self.doi,
            'abstract': self.abstract,
            'keywords': self.keywords,
            'bib_key': self.bib_key,
            'entry_type': self.entry_type,
            'hardware_tags': self.hardware_tags,
            'architecture_tags': self.architecture_tags,
            'era_tags': self.era_tags,
            'simulation_tags': self.simulation_tags,
            'other_tags': self.other_tags,
            'main_contribution': self.main_contribution,
            'limitations': self.limitations,
            'research_gaps': self.research_gaps,
            'novelty_score': self.novelty_score,
            'has_open_source': self.has_open_source,
            'github_url': self.github_url,
            'citation_count': self.citation_count,
            'personal_summary': self.personal_summary,
            'user_tags': self.user_tags,
            'ai_analyzed': self.ai_analyzed,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        } 