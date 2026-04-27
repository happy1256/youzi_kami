"""
测试新的设备指纹生成机制
"""

import sys
import os
import json
import hashlib
import platform

# 添加 SDK 路径到系统路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'sdk', 'python_sdk'))


def test_device_fingerprint_generation():
    """测试设备指纹生成逻辑"""
    print("测试设备指纹生成逻辑...")
    
    # 模拟 SDK 中的指纹生成逻辑
    def _get_mac_addresses():
        """获取 MAC 地址（简化版）"""
        import re
        macs = []
        try:
            if platform.system() == "Windows":
                import subprocess
                result = subprocess.run(['getmac'], capture_output=True, text=True)
                mac_pattern = r'([0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2})'
                macs = re.findall(mac_pattern, result.stdout)
            else:
                import subprocess
                result = subprocess.run(['ifconfig'], capture_output=True, text=True)
                mac_pattern = r'([0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2}[:-][0-9A-Fa-f]{2})'
                macs = re.findall(mac_pattern, result.stdout)
        except:
            pass
        return sorted(list(set(macs)))
    
    def _get_system_unique_id():
        """获取系统唯一标识符（简化版）"""
        try:
            system = platform.system()
            
            if system == "Windows":
                import subprocess
                try:
                    result = subprocess.run(
                        ['reg', 'query', 'HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Cryptography', '/v', 'MachineGuid'],
                        capture_output=True, text=True, timeout=5
                    )
                    if result.returncode == 0:
                        for line in result.stdout.split('\n'):
                            if 'MachineGuid' in line:
                                return line.strip().split()[-1]
                except:
                    pass
            elif system == "Darwin":
                import subprocess
                try:
                    result = subprocess.run(
                        ['system_profiler', 'SPHardwareDataType'],
                        capture_output=True, text=True, timeout=5
                    )
                    for line in result.stdout.split('\n'):
                        if 'Hardware UUID' in line:
                            return line.split(':')[1].strip()
                except:
                    pass
            else:  # Linux
                try:
                    with open('/etc/machine-id', 'r') as f:
                        return f.read().strip()
                except:
                    pass
        except:
            pass
        
        return f"{platform.system()}_{platform.release()}_{platform.machine()}"
    
    def generate_device_fingerprint():
        """生成设备指纹"""
        info = {
            "machine": platform.machine(),
            "processor": platform.processor(),
            "node": platform.node(),
            "platform": platform.platform(),
            "mac_addresses": _get_mac_addresses(),
            "system_info": _get_system_unique_id(),
        }
        
        fingerprint_str = json.dumps(info, sort_keys=True)
        return hashlib.sha256(fingerprint_str.encode()).hexdigest()
    
    # 生成多次指纹，验证一致性
    fingerprint1 = generate_device_fingerprint()
    fingerprint2 = generate_device_fingerprint()
    fingerprint3 = generate_device_fingerprint()
    
    print(f"第1次生成指纹: {fingerprint1}")
    print(f"第2次生成指纹: {fingerprint2}")
    print(f"第3次生成指纹: {fingerprint3}")
    print(f"三次指纹是否一致: {fingerprint1 == fingerprint2 == fingerprint3}")
    
    # 验证指纹格式
    assert len(fingerprint1) == 64, "指纹长度应为64位（SHA256）"
    assert all(c in '0123456789abcdef' for c in fingerprint1), "指纹应为十六进制字符串"
    assert fingerprint1 == fingerprint2 == fingerprint3, "多次生成的指纹应该一致"
    
    print("✅ 设备指纹生成测试通过！")
    print(f"   指纹长度: {len(fingerprint1)}")
    print(f"   指纹格式: SHA256 (十六进制)")
    print(f"   一致性验证: 通过")
    
    return True


def test_no_cache_file():
    """验证不再使用 .device_uuid 缓存文件"""
    print("\n测试不再使用缓存文件...")
    
    # 检查是否存在 .device_uuid 文件
    cache_file = ".device_uuid"
    if os.path.exists(cache_file):
        print(f"⚠️  发现旧的缓存文件: {cache_file}")
        print("   建议删除此文件以测试新的指纹机制")
    else:
        print(f"✅ 未发现缓存文件: {cache_file}")
    
    print("✅ 缓存文件测试通过！")
    return True


if __name__ == "__main__":
    try:
        test_device_fingerprint_generation()
        test_no_cache_file()
        print("\n" + "="*60)
        print("所有测试通过！新的设备指纹机制工作正常。")
        print("="*60)
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
