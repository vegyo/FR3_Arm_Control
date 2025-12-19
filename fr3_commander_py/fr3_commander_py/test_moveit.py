from moveit_configs_utils import MoveItConfigsBuilder
import rclpy
import time
from moveit.planning import MoveItPy
from moveit.planning import PlanningComponent

def main(args=None):
    rclpy.init(args=args)
    
    print("Initializing MoveItPy...", flush=True)
    
    robot = MoveItPy(node_name="moveit_py") 
    
    print("====================================================", flush=True)
    print("MoveItPy Initialized! Waiting 5s for Gazebo...", flush=True)
    print("====================================================", flush=True)
    time.sleep(5.0) 

    arm: PlanningComponent = robot.get_planning_component("arm")
    arm.set_start_state_to_current_state()
    print("Setting goal to JOINT VALUES...", flush=True)
    arm.set_goal_state(configuration_name="pos1")
    print("Starting planning...", flush=True)
    plan_result = arm.plan()
    if plan_result:
        print("Plan succeeded! Executing...", flush=True)
        robot.execute(plan_result.trajectory, controllers=[])
    else:
        print("Plan failed!", flush=True)

    time.sleep(2.0)
    rclpy.shutdown()

if __name__ == "__main__":
    main()