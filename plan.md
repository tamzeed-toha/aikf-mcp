# plan


# goal:
- to make ai-kalman filter easy to use for any system (primary goal)


# inputs:
- dynamics function f and measurement function h
## optionals:
- system description
- sensor proterties
- if this is a real system: how to execute the system

outputs:
- fully trained ai kalman filter.
- at least one example trajectory and its analysis. maybe it can simulate many motifs to see which one is the most observable and include them in analysis.
- comparison with ekf, ukf and vanilla kf.\
- code for real time use. the whole purpose of this project is to build a real time ai kalman filter estimate for any system.

future plan: (ai agents discard this for now)
- maybe include observable motifs in control strategy so that ai kalman filter can shine.
- hosting a website for this.
