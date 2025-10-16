#!/usr/bin/env python3
"""
PDF颜色修复模块
直接修复PDF解析过程中的颜色值问题
"""

import re
import logging
from typing import Union, Optional

logger = logging.getLogger(__name__)

class PDFColorFixer:
    """PDF颜色值修复器"""
    
    def __init__(self):
        """初始化颜色修复器"""
        # 预编译正则表达式以提高性能
        self.percentage_pattern = re.compile(r"'P(\d+)'")
        self.invalid_color_pattern = re.compile(r"/'P(\d+)'")
    
    def fix_percentage_color(self, color_str: str) -> Optional[float]:
        """
        修复百分比颜色值
        
        Args:
            color_str: 颜色字符串，如 "'P58'" 或 "/'P80'"
            
        Returns:
            修复后的浮点数颜色值 (0.0-1.0)
        """
        try:
            # 提取百分比数值
            match = self.percentage_pattern.search(color_str) or self.invalid_color_pattern.search(color_str)
            
            if match:
                percentage = int(match.group(1))
                # 将百分比转换为0-1之间的浮点数
                normalized_value = percentage / 100.0
                
                # 确保值在有效范围内
                normalized_value = max(0.0, min(1.0, normalized_value))
                
                logger.debug(f"修复颜色值: {color_str} -> {normalized_value}")
                return normalized_value
            
            return None
            
        except (ValueError, AttributeError) as e:
            logger.warning(f"无法修复颜色值 {color_str}: {e}")
            return None
    
    def fix_color_value(self, value: Union[str, float, int]) -> float:
        """
        修复各种类型的颜色值
        
        Args:
            value: 颜色值（字符串、浮点数或整数）
            
        Returns:
            修复后的浮点数颜色值
        """
        # 如果已经是有效的浮点数
        if isinstance(value, (int, float)):
            return max(0.0, min(1.0, float(value)))
        
        # 如果是字符串
        if isinstance(value, str):
            # 尝试修复百分比格式
            fixed_value = self.fix_percentage_color(value)
            if fixed_value is not None:
                return fixed_value
            
            # 尝试直接转换为浮点数
            try:
                # 移除可能的引号和斜杠
                clean_value = value.strip("'\"/ ")
                return max(0.0, min(1.0, float(clean_value)))
            except ValueError:
                pass
            
            # 如果包含百分号，处理百分比
            if '%' in value:
                try:
                    percentage = float(value.replace('%', ''))
                    return max(0.0, min(1.0, percentage / 100.0))
                except ValueError:
                    pass
        
        # 默认返回中等灰度
        logger.warning(f"无法解析颜色值 {value}，使用默认值 0.5")
        return 0.5

# 全局颜色修复器实例
color_fixer = PDFColorFixer()

def patch_pdfminer_color_handling():
    """
    修补pdfminer的颜色处理函数
    """
    try:
        import pdfminer.pdfinterp as pdfinterp
        
        # 保存原始的颜色设置函数
        if hasattr(pdfinterp.PDFPageInterpreter, '_original_do_CS'):
            return  # 已经修补过了
        
        original_do_CS = getattr(pdfinterp.PDFPageInterpreter, 'do_CS', None)
        original_do_cs = getattr(pdfinterp.PDFPageInterpreter, 'do_cs', None)
        original_do_SC = getattr(pdfinterp.PDFPageInterpreter, 'do_SC', None)
        original_do_sc = getattr(pdfinterp.PDFPageInterpreter, 'do_sc', None)
        original_do_G = getattr(pdfinterp.PDFPageInterpreter, 'do_G', None)
        original_do_g = getattr(pdfinterp.PDFPageInterpreter, 'do_g', None)
        
        def safe_do_CS(self, seq):
            """安全的颜色空间设置"""
            try:
                if original_do_CS:
                    return original_do_CS(self, seq)
            except Exception as e:
                logger.debug(f"颜色空间设置失败，使用默认值: {e}")
        
        def safe_do_cs(self, seq):
            """安全的颜色空间设置（小写）"""
            try:
                if original_do_cs:
                    return original_do_cs(self, seq)
            except Exception as e:
                logger.debug(f"颜色空间设置失败，使用默认值: {e}")
        
        def safe_do_SC(self, seq):
            """安全的描边颜色设置"""
            try:
                # 修复颜色值
                fixed_seq = [color_fixer.fix_color_value(val) for val in seq]
                if original_do_SC:
                    return original_do_SC(self, fixed_seq)
            except Exception as e:
                logger.debug(f"描边颜色设置失败: {e}")
        
        def safe_do_sc(self, seq):
            """安全的描边颜色设置（小写）"""
            try:
                # 修复颜色值
                fixed_seq = [color_fixer.fix_color_value(val) for val in seq]
                if original_do_sc:
                    return original_do_sc(self, fixed_seq)
            except Exception as e:
                logger.debug(f"描边颜色设置失败: {e}")
        
        def safe_do_G(self, seq):
            """安全的灰度设置"""
            try:
                # 修复灰度值
                if seq:
                    fixed_gray = color_fixer.fix_color_value(seq[0])
                    if original_do_G:
                        return original_do_G(self, [fixed_gray])
            except Exception as e:
                logger.debug(f"灰度设置失败: {e}")
        
        def safe_do_g(self, seq):
            """安全的灰度设置（小写）"""
            try:
                # 修复灰度值
                if seq:
                    fixed_gray = color_fixer.fix_color_value(seq[0])
                    if original_do_g:
                        return original_do_g(self, [fixed_gray])
            except Exception as e:
                logger.debug(f"灰度设置失败: {e}")
        
        # 应用修补
        if original_do_CS:
            pdfinterp.PDFPageInterpreter._original_do_CS = original_do_CS
            pdfinterp.PDFPageInterpreter.do_CS = safe_do_CS
        
        if original_do_cs:
            pdfinterp.PDFPageInterpreter._original_do_cs = original_do_cs
            pdfinterp.PDFPageInterpreter.do_cs = safe_do_cs
        
        if original_do_SC:
            pdfinterp.PDFPageInterpreter._original_do_SC = original_do_SC
            pdfinterp.PDFPageInterpreter.do_SC = safe_do_SC
        
        if original_do_sc:
            pdfinterp.PDFPageInterpreter._original_do_sc = original_do_sc
            pdfinterp.PDFPageInterpreter.do_sc = safe_do_sc
        
        if original_do_G:
            pdfinterp.PDFPageInterpreter._original_do_G = original_do_G
            pdfinterp.PDFPageInterpreter.do_G = safe_do_G
        
        if original_do_g:
            pdfinterp.PDFPageInterpreter._original_do_g = original_do_g
            pdfinterp.PDFPageInterpreter.do_g = safe_do_g
        
        logger.info("✅ PDFMiner颜色处理已修补")
        
    except ImportError:
        logger.warning("PDFMiner未安装，跳过颜色修补")
    except Exception as e:
        logger.error(f"PDFMiner颜色修补失败: {e}")

def patch_markitdown_pdf_handling():
    """
    修补MarkItDown的PDF处理
    """
    try:
        # 在导入时自动应用修补
        patch_pdfminer_color_handling()
        
        # 也可以修补其他PDF库
        patch_pypdf_color_handling()
        
    except Exception as e:
        logger.error(f"MarkItDown PDF处理修补失败: {e}")

def patch_pypdf_color_handling():
    """
    修补PyPDF的颜色处理
    """
    try:
        import pypdf
        logger.debug("PyPDF颜色处理修补（如果需要）")
    except ImportError:
        pass

# 自动应用修补
def apply_pdf_color_fixes():
    """应用所有PDF颜色修复"""
    logger.info("🔧 应用PDF颜色修复...")
    patch_markitdown_pdf_handling()
    logger.info("✅ PDF颜色修复已应用")

if __name__ == "__main__":
    # 测试颜色修复器
    fixer = PDFColorFixer()
    
    test_values = ["'P58'", "/'P80'", "'P88'", "/'P96'", "0.5", "50%", "invalid"]
    
    print("测试颜色值修复:")
    for value in test_values:
        fixed = fixer.fix_color_value(value)
        print(f"{value:10} -> {fixed:.3f}")
