#!/usr/bin/env python3
"""
数据库重置脚本 - 清空数据库并重新导入数据
"""

import os
import sys
import requests
import time

# 添加项目路径
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend', 'app'))

from backend.app.database import engine, init_db
from backend.app.models import Base
from config import Config

def reset_database():
    """重置数据库"""
    print("🗃️ 重置数据库...")
    
    try:
        # 删除所有表
        print("   删除现有表...")
        Base.metadata.drop_all(bind=engine)
        
        # 重新创建表
        print("   创建新表...")
        init_db()
        
        print("✅ 数据库重置成功!")
        return True
        
    except Exception as e:
        print(f"❌ 数据库重置失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def check_backend_running():
    """检查后端是否运行"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def import_sample_data():
    """导入示例数据"""
    print("📚 导入示例论文数据...")
    
    sample_bibtex = """@article{arute2019quantum,
  title={Quantum supremacy using a programmable superconducting processor},
  author={Arute, Frank and Arya, Kunal and Babbush, Ryan and Bacon, Dave and Bardin, Joseph C and Barends, Rami and Biswas, Rudradeep and Boixo, Sergio and Brandao, Fernando GSL and Buell, David A and others},
  journal={Nature},
  volume={574},
  number={7779},
  pages={505--510},
  year={2019},
  publisher={Nature Publishing Group},
  abstract={The promise of quantum computers is that certain computational tasks might be executed exponentially faster on a quantum processor than on a classical processor. A fundamental challenge is to build a high-fidelity processor capable of running quantum algorithms in an exponentially large computational space. Here we report the use of a processor with programmable superconducting qubits to create quantum states on 53 qubits, corresponding to a computational space of dimension 2^53. Measurements from repeated experiments sample the corresponding probability distribution, which we verify using classical simulations. Our Sycamore processor takes about 200 seconds to sample one instance of a quantum circuit a million times—our benchmarks currently indicate that the equivalent task for a state-of-the-art classical supercomputer would take approximately 10,000 years.}
}

@article{preskill2018quantum,
  title={Quantum computing in the NISQ era and beyond},
  author={Preskill, John},
  journal={Quantum},
  volume={2},
  pages={79},
  year={2018},
  publisher={Verein zur Förderung des Open Access Publizierens in den Quantenwissenschaften},
  abstract={Noisy Intermediate-Scale Quantum (NISQ) technology will be available in the near future. Quantum computers with 50-100 qubits may be able to perform tasks which surpass the capabilities of today's classical digital computers, but noise in quantum gates will limit the size of quantum circuits that can be executed reliably. NISQ devices will be useful tools for exploring many-body quantum physics, and may have other useful applications, but the 100-qubit quantum computer will not change the world right away. Quantum technologists should continue to strive for more accurate quantum gates and, eventually, fully fault-tolerant quantum computing.}
}

@article{kandala2017hardware,
  title={Hardware-efficient variational quantum eigensolver for small molecules and quantum magnets},
  author={Kandala, Abhinav and Mezzacapo, Antonio and Temme, Kristan and Takita, Maika and Brink, Markus and Chow, Jerry M and Gambetta, Jay M},
  journal={Nature},
  volume={549},
  number={7671},
  pages={242--246},
  year={2017},
  publisher={Nature Publishing Group},
  abstract={Many challenging computational problems in chemistry and materials science are quantum mechanical in nature and might be amenable to efficient solution on a quantum computer. The variational quantum eigensolver (VQE) is a promising near-term algorithm that combines classical and quantum computation to find molecular ground states. Here we report the implementation of VQE on a superconducting quantum processor to calculate the ground-state energies of molecules as large as BeH2. We develop hardware-efficient trial wavefunctions that respect the native connectivity of our quantum processor while maintaining chemical accuracy.}
}

@article{foxen2020demonstrating,
  title={Demonstrating a continuous set of two-qubit gates for near-term quantum algorithms},
  author={Foxen, Brooks and Neill, Charles and Dunsworth, Andrew and Roushan, Pedram and Chiaro, Benjamin and Megrant, Anthony and Kelly, Julian and Chen, Zijun and Satzinger, Kevin and Barends, Rami and others},
  journal={Physical Review Letters},
  volume={125},
  number={12},
  pages={120504},
  year={2020},
  publisher={APS},
  abstract={We demonstrate a continuous two-qubit gate set on a superconducting quantum processor. The gates are implemented using a tunable coupler that allows us to control the interaction between qubits. We characterize the gate set using process tomography and show that we can achieve average gate fidelities exceeding 99%. This work provides a foundation for implementing near-term quantum algorithms on superconducting quantum processors.}
}

@article{erhard2019characterizing,
  title={Characterizing large-scale quantum computers via cycle benchmarking},
  author={Erhard, Alexander and Wallman, Joel J and Postler, Lukas and Meth, Michael and Stricker, Roman and Sriarunothai, Tuhin and Friis, Nicolai and Michalski, Rainer and Riste, Diego and Schindler, Philipp and others},
  journal={Nature Communications},
  volume={10},
  number={1},
  pages={1--7},
  year={2019},
  publisher={Nature Publishing Group},
  abstract={Quantum computers promise to solve certain problems exponentially faster than classical computers. While we are still in the early stages of quantum computing, characterizing the performance of current quantum devices is crucial for their development. Here we present cycle benchmarking, a protocol for characterizing quantum processors that scales to large system sizes. We demonstrate our protocol on a 20-qubit trapped-ion quantum computer and show that it provides detailed information about gate performance across the entire device.}
}"""

    try:
        response = requests.post(
            "http://localhost:8000/api/papers/import/text",
            data={"bib_content": sample_bibtex},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"✅ 导入成功! 导入了 {result.get('imported_count', 0)} 篇论文")
                return True
            else:
                print(f"❌ 导入失败: {result.get('error', '未知错误')}")
                return False
        else:
            print(f"❌ 导入请求失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 导入数据异常: {str(e)}")
        return False

def run_ai_analysis():
    """运行AI分析"""
    print("🤖 开始AI分析...")
    
    # 检查AI配置
    ai_config = Config.get_active_ai_config()
    if not ai_config["available"]:
        print(f"⚠️ AI API未配置，跳过分析")
        return False
    
    try:
        response = requests.post(
            "http://localhost:8000/api/papers/analyze",
            timeout=120  # 增加超时时间
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"✅ AI分析完成! 分析了 {result.get('analyzed_count', 0)} 篇论文")
                if result.get('errors'):
                    print(f"⚠️ 部分错误: {len(result['errors'])} 个")
                return True
            else:
                print(f"❌ AI分析失败: {result.get('error', '未知错误')}")
                return False
        else:
            print(f"❌ AI分析请求失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ AI分析异常: {str(e)}")
        return False

def verify_results():
    """验证结果"""
    print("🔍 验证分析结果...")
    
    try:
        # 获取统计信息
        response = requests.get("http://localhost:8000/api/papers/statistics", timeout=10)
        if response.status_code == 200:
            stats = response.json()
            total = stats.get('total_papers', 0)
            analyzed = stats.get('ai_analyzed_papers', 0)
            
            print(f"📊 统计结果:")
            print(f"   总论文数: {total}")
            print(f"   已分析数: {analyzed}")
            print(f"   分析率: {stats.get('ai_analysis_rate', 0):.1%}")
            
            if analyzed > 0:
                # 获取一篇论文的详细信息
                papers_response = requests.get("http://localhost:8000/api/papers/?has_ai_analysis=true&limit=1")
                if papers_response.status_code == 200:
                    papers = papers_response.json()
                    if papers:
                        paper = papers[0]
                        print(f"\n📄 示例分析结果:")
                        print(f"   论文: {paper.get('title', '')[:50]}...")
                        print(f"   硬件标签: {paper.get('hardware_tags', [])}")
                        print(f"   架构标签: {paper.get('architecture_tags', [])}")
                        print(f"   时代标签: {paper.get('era_tags', [])}")
                        print(f"   主要贡献: {paper.get('main_contribution', '')[:100]}...")
                        
                        return True
            
            return analyzed > 0
        else:
            print(f"❌ 获取统计信息失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 验证异常: {str(e)}")
        return False

def main():
    """主函数"""
    print("🔄 数据库重置和重新初始化")
    print("="*60)
    

    
    # 2. 检查后端是否运行
    print("🔗 检查后端服务...")
    if not check_backend_running():
        print("❌ 后端服务未运行，请先启动:")
        print("   python src/quick_start.py")
        return False
    print("✅ 后端服务正常")
    
    print()
    
    # 3. 导入示例数据
    if not import_sample_data():
        print("❌ 数据导入失败")
        return False
    
    print()
    
    # 4. 等待一下确保数据已保存
    print("⏳ 等待数据保存...")
    time.sleep(2)
    
    # 5. 运行AI分析
    if not run_ai_analysis():
        print("❌ AI分析失败")
        return False
    
    print()
    
    # 6. 验证结果
    if not verify_results():
        print("❌ 结果验证失败")
        return False
    
        # 1. 重置数据库
    if not reset_database():
        print("❌ 数据库重置失败，退出")
        return False
    
    print()
    print("\n" + "="*60)
    print("🎉 数据库重置和初始化完成!")
    print("\n💡 现在您可以:")
    print("   1. 访问前端: streamlit run src/frontend/app.py")
    print("   2. 查看论文浏览页面的AI分析结果")
    print("   3. 使用多维筛选功能")
    print("   4. 在数据统计页面查看标签分布")
    
    return True

if __name__ == "__main__":
    main() 