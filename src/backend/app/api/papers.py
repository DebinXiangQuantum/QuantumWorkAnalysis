from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import os
import tempfile

from ..database import get_db
from ..services.paper_service import PaperService

router = APIRouter(prefix="/api/papers", tags=["papers"])

# Pydantic模型
class PaperResponse(BaseModel):
    id: int
    title: str
    authors: Optional[List[str]]
    corresponding_author: Optional[str]
    institutions: Optional[List[str]]
    publication_date: Optional[str]
    journal: Optional[str]
    doi: Optional[str]
    abstract: Optional[str]
    keywords: Optional[List[str]]
    bib_key: Optional[str]
    entry_type: Optional[str]
    hardware_tags: Optional[str]
    architecture_tags: Optional[str]
    era_tags: Optional[str]
    simulation_tags: Optional[str]
    other_tags: Optional[List[str]]
    main_contribution: Optional[str]
    limitations: Optional[str]
    research_gaps: Optional[List[str]]
    novelty_score: Optional[str]
    has_open_source: Optional[bool]
    github_url: Optional[str]
    citation_count: Optional[int]
    personal_summary: Optional[str]
    user_tags: Optional[List[str]]
    ai_analyzed: bool
    created_at: Optional[str]
    updated_at: Optional[str]

    class Config:
        from_attributes = True

class PaperUpdateRequest(BaseModel):
    personal_summary: Optional[str] = None
    user_tags: Optional[List[str]] = None
    main_contribution: Optional[str] = None
    limitations: Optional[str] = None
    corresponding_author: Optional[str] = None
    citation_count: Optional[int] = None

class ImportResponse(BaseModel):
    success: bool
    imported_count: int
    skipped_count: int
    errors: List[str]
    error: Optional[str] = None

class StatisticsResponse(BaseModel):
    total_papers: int
    ai_analyzed_papers: int
    ai_analysis_rate: float
    tag_statistics: Dict[str, Dict[str, int]]

@router.get("/", response_model=List[PaperResponse])
async def get_papers(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    hardware_tags: Optional[str] = None,
    architecture_tags: Optional[str] = None,
    era_tags: Optional[str] = None,
    simulation_tags: Optional[str] = None,
    other_tags: Optional[str] = None,
    has_ai_analysis: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """获取论文列表"""
    try:
        paper_service = PaperService(db)
        
        # 解析标签参数
        def parse_tags(tags_str: Optional[str]) -> Optional[List[str]]:
            if tags_str:
                return [tag.strip() for tag in tags_str.split(",") if tag.strip()]
            return None
        
        papers = paper_service.get_papers(
            skip=skip,
            limit=limit,
            search=search,
            hardware_tags=parse_tags(hardware_tags),
            architecture_tags=parse_tags(architecture_tags),
            era_tags=parse_tags(era_tags),
            simulation_tags=parse_tags(simulation_tags),
            other_tags=parse_tags(other_tags),
            has_ai_analysis=has_ai_analysis
        )
        
        # 使用to_dict方法转换，避免datetime字段问题
        return [PaperResponse(**paper.to_dict()) for paper in papers]
    except Exception as e:
        print(f"获取论文列表错误: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"获取论文列表失败: {str(e)}")

@router.get("/statistics", response_model=StatisticsResponse)
async def get_statistics(db: Session = Depends(get_db)):
    """获取统计信息"""
    try:
        paper_service = PaperService(db)
        stats = paper_service.get_statistics()
        return StatisticsResponse(**stats)
    except Exception as e:
        print(f"统计接口错误: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")

@router.get("/tags/all")
async def get_all_tags(db: Session = Depends(get_db)):
    """获取所有标签"""
    try:
        paper_service = PaperService(db)
        return paper_service.get_all_tags()
    except Exception as e:
        print(f"获取标签错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取标签失败: {str(e)}")

@router.post("/analyze")
async def analyze_papers_with_ai(
    paper_ids: Optional[List[int]] = None,
    db: Session = Depends(get_db)
):
    """使用AI分析论文"""
    try:
        paper_service = PaperService(db)
        result = paper_service.analyze_papers_with_ai(paper_ids)
        return result
    except Exception as e:
        print(f"AI分析错误: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"AI分析失败: {str(e)}")

@router.post("/import/file", response_model=ImportResponse)
async def import_from_bib_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """从BibTeX文件导入论文"""
    if not file.filename.endswith('.bib'):
        raise HTTPException(status_code=400, detail="只支持.bib文件")
    
    paper_service = PaperService(db)
    
    # 保存临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix='.bib') as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_file_path = tmp_file.name
    
    try:
        result = paper_service.import_from_bib_file(tmp_file_path)
        return ImportResponse(**result)
    finally:
        # 清理临时文件
        os.unlink(tmp_file_path)

@router.post("/import/text", response_model=ImportResponse)
async def import_from_bib_text(
    bib_content: str = Form(...),
    db: Session = Depends(get_db)
):
    """从BibTeX文本导入论文"""
    try:
        print(f"接收到BibTeX内容，长度: {len(bib_content)}")
        print(f"内容预览: {bib_content[:200]}...")
        
        paper_service = PaperService(db)
        result = paper_service.import_from_bib_string(bib_content)
        
        print(f"导入结果: {result}")
        return ImportResponse(**result)
    except Exception as e:
        print(f"导入错误: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")

@router.get("/{paper_id}", response_model=PaperResponse)
async def get_paper(paper_id: int, db: Session = Depends(get_db)):
    """获取单篇论文详情"""
    try:
        paper_service = PaperService(db)
        paper = paper_service.get_paper_by_id(paper_id)
        
        if not paper:
            raise HTTPException(status_code=404, detail="论文不存在")
        
        # 使用to_dict方法转换
        return PaperResponse(**paper.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        print(f"获取论文详情错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取论文详情失败: {str(e)}")

@router.put("/{paper_id}", response_model=PaperResponse)
async def update_paper(
    paper_id: int,
    update_request: PaperUpdateRequest,
    db: Session = Depends(get_db)
):
    """更新论文信息"""
    try:
        paper_service = PaperService(db)
        
        update_data = update_request.dict(exclude_unset=True)
        paper = paper_service.update_paper(paper_id, update_data)
        
        if not paper:
            raise HTTPException(status_code=404, detail="论文不存在")
        
        # 使用to_dict方法转换
        return PaperResponse(**paper.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        print(f"更新论文错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新论文失败: {str(e)}")

@router.delete("/{paper_id}")
async def delete_paper(paper_id: int, db: Session = Depends(get_db)):
    """删除论文"""
    try:
        paper_service = PaperService(db)
        
        success = paper_service.delete_paper(paper_id)
        if not success:
            raise HTTPException(status_code=404, detail="论文不存在")
        
        return {"message": "论文删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"删除论文错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除论文失败: {str(e)}") 