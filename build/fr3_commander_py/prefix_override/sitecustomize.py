import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/a/zyj/FR3_Arm_Control/install/fr3_commander_py'
