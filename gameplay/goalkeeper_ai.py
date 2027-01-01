"""IFFS goalkeeper decision AI (engine-independent Python).
Integrate by calling update() every gameplay tick with ball/player state.
Coordinates: goal center at (0,0), goal width on X axis; ball velocity in m/s.
"""
from dataclasses import dataclass
from enum import Enum
import math

class GKState(str, Enum):
    READY="ready"; TRACK="track"; DIVE_LEFT="dive_left"
    DIVE_RIGHT="dive_right"; CATCH="catch"; RECOVER="recover"

@dataclass
class Ball:
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float

@dataclass
class GKOutput:
    state: GKState
    target_x: float
    target_y: float
    animation: str
    move_speed: float
    react: bool

class GoalkeeperAI:
    def __init__(self, goal_width=7.32, goal_height=2.44):
        self.goal_width=goal_width
        self.goal_height=goal_height
        self.state=GKState.READY
        self.cooldown=0.0
        self.target_x=0.0

    def _predict_goal_crossing(self, ball):
        # Goal plane is y=0. Estimate crossing using linear motion.
        if ball.vy >= -0.05 or ball.y <= 0:
            return None
        t=-ball.y/ball.vy
        if t < 0 or t > 2.0:
            return None
        return (ball.x+ball.vx*t, ball.z+ball.vz*t, t)

    def update(self, ball, dt, opponent_shooting=False):
        self.cooldown=max(0.0,self.cooldown-dt)
        predicted=self._predict_goal_crossing(ball)
        if predicted is None:
            self.state=GKState.READY
            return GKOutput(self.state,0.0,-0.65,"IFFS_GK_Idle",2.0,False)

        x,z,t=predicted
        half=self.goal_width*0.5
        # Ignore shots clearly outside the frame.
        if abs(x)>half+0.45 or z<0.05 or z>self.goal_height+0.35:
            self.state=GKState.TRACK
            return GKOutput(self.state,max(-1.2,min(1.2,x*0.35)),-0.65,
                            "IFFS_GK_Idle",2.4,False)

        self.target_x=max(-1.35,min(1.35,x))
        # Catch reachable, slow shots; dive for shots outside the keeper's central reach.
        reachable=abs(x-self.target_x)<0.42 and 0.35<z<1.85
        if reachable and abs(ball.vy)<11.0:
            self.state=GKState.CATCH
            anim="IFFS_GK_Catch"
        elif x < -0.55:
            self.state=GKState.DIVE_LEFT
            anim="IFFS_GK_Save_Left"
        elif x > 0.55:
            self.state=GKState.DIVE_RIGHT
            anim="IFFS_GK_Save_Right"
        else:
            self.state=GKState.TRACK
            anim="IFFS_GK_Idle"

        react=opponent_shooting and self.cooldown<=0.0 and t<1.25
        if react:
            self.cooldown=0.35
        return GKOutput(self.state,self.target_x,-0.65,anim,3.0,react)

# Example:
# ai=GoalkeeperAI()
# command=ai.update(Ball(0.8,12,0.9,0,-14,0),1/60,True)
