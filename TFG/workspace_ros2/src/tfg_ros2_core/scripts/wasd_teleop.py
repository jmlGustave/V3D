#!/usr/bin/env python3
"""Teleoperación intuitiva WASD para TurtleBot3 en /cmd_vel (con use_sim_time)."""

import select
import sys
import termios
import tty

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node

HELP_MSG = """
==========================================
   Teleoperación WASD - TurtleBot3 TFG
==========================================
   W : Avanzar        S : Retroceder
   A : Girar izq.     D : Girar der.
   Q : Curva izq.     E : Curva der.
   ESPACIO : Frenar en seco

   + / - : Subir / bajar velocidad (10%)
   Ctrl+C : Salir
==========================================
"""

# (linear_x_factor, angular_z_factor)
KEY_BINDINGS = {
    "w": (1.0, 0.0),
    "s": (-1.0, 0.0),
    "a": (0.0, 1.0),
    "d": (0.0, -1.0),
    "q": (1.0, 0.6),
    "e": (1.0, -0.6),
    " ": (0.0, 0.0),
}


def read_key(timeout: float = 0.15) -> str:
    """Lee una tecla sin bloquear; devuelve '' si no se pulsa nada en `timeout` s."""
    rlist, _, _ = select.select([sys.stdin], [], [], timeout)
    if rlist:
        return sys.stdin.read(1).lower()
    return ""


class WasdTeleopNode(Node):
    def __init__(self) -> None:
        super().__init__("wasd_teleop")
        self.declare_parameter("linear_speed", 0.20)
        self.declare_parameter("angular_speed", 0.80)
        self.linear_speed = float(self.get_parameter("linear_speed").value)
        self.angular_speed = float(self.get_parameter("angular_speed").value)
        self.pub = self.create_publisher(Twist, "/cmd_vel", 10)

    def send_twist(self, lin: float, ang: float) -> None:
        msg = Twist()
        msg.linear.x = float(lin)
        msg.angular.z = float(ang)
        self.pub.publish(msg)


def main() -> None:
    rclpy.init()
    node = WasdTeleopNode()

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    print(HELP_MSG)
    print(f"Velocidad actual -> lineal: {node.linear_speed:.2f} m/s | angular: {node.angular_speed:.2f} rad/s")

    try:
        tty.setraw(fd)
        while rclpy.ok():
            key = read_key(timeout=0.20)
            if key == "\x03":  # Ctrl+C
                break
            elif key in ("+", "="):
                node.linear_speed = min(0.22, node.linear_speed * 1.1)
                node.angular_speed = min(2.50, node.angular_speed * 1.1)
                print(
                    f"\rVelocidad -> lineal: {node.linear_speed:.2f} m/s | angular: {node.angular_speed:.2f} rad/s   ",
                    end="",
                    flush=True,
                )
            elif key in ("-", "_"):
                node.linear_speed = max(0.05, node.linear_speed * 0.9)
                node.angular_speed = max(0.20, node.angular_speed * 0.9)
                print(
                    f"\rVelocidad -> lineal: {node.linear_speed:.2f} m/s | angular: {node.angular_speed:.2f} rad/s   ",
                    end="",
                    flush=True,
                )
            elif key in KEY_BINDINGS:
                lin_f, ang_f = KEY_BINDINGS[key]
                node.send_twist(lin_f * node.linear_speed, ang_f * node.angular_speed)
            else:
                # Auto-stop al soltar la tecla para evitar choques
                node.send_twist(0.0, 0.0)
    finally:
        node.send_twist(0.0, 0.0)
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        print("\n[OK] Teleoperación detenida (robot frenado).")
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
