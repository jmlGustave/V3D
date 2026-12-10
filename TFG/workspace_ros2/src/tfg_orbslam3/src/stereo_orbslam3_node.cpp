#include <functional>
#include <memory>
#include <stdexcept>
#include <string>

#include <Eigen/Core>
#include <Eigen/Geometry>
#include <cv_bridge/cv_bridge.h>
#include <message_filters/subscriber.h>
#include <message_filters/sync_policies/approximate_time.h>
#include <message_filters/synchronizer.h>
#include <nav_msgs/msg/odometry.hpp>
#include <rclcpp/rclcpp.hpp>
#include <rmw/qos_profiles.h>
#include <sensor_msgs/msg/image.hpp>

#include "System.h"
using namespace std;
class StereoOrbSlam3Node : public rclcpp::Node
{
public:
  StereoOrbSlam3Node()
  : Node("stereo_orbslam3_node")
  {
    this->declare_parameter<std::string>("voc_file", "/opt/ORB_SLAM3/Vocabulary/ORBvoc.txt");
    this->declare_parameter<std::string>("settings_file", "");
    this->declare_parameter<bool>("use_viewer", false);
    this->declare_parameter<std::string>("odom_topic", "/orbslam3/odom");
    // Instancia el motor de ORB-SLAM3 en slam
    string voc_file = this->get_parameter("voc_file").as_string();
    string settings_file = this->get_parameter("settings_file").as_string();
    bool use_viewer = this->get_parameter("use_viewer").as_bool();
    string odom_topic = this->get_parameter("odom_topic").as_string();

    // Crea el publicador Odometry y los suscriptores a las imágenes
    if (settings_file.empty()) {
      throw std::runtime_error("El parámetro 'settings_file' es obligatorio.");
    }

    slam_ = std::make_unique<ORB_SLAM3::System>(
      voc_file, settings_file, ORB_SLAM3::System::STEREO, use_viewer);
    odom_pub_ = this->create_publisher<nav_msgs::msg::Odometry>(odom_topic, 50);
    left_sub_.subscribe(this, "/camera/left/image_raw", rmw_qos_profile_sensor_data);
    right_sub_.subscribe(this, "/camera/right/image_raw", rmw_qos_profile_sensor_data);
    sync_ = std::make_shared<Synchronizer>(SyncPolicy(20), left_sub_, right_sub_);
    sync_->registerCallback(
      std::bind(&StereoOrbSlam3Node::onStereoImages, this,
                std::placeholders::_1, std::placeholders::_2));
  }

  ~StereoOrbSlam3Node() override
  {
    if (slam_) {
      slam_->Shutdown();
    }
  }

private:
  using SyncPolicy = message_filters::sync_policies::ApproximateTime<
    sensor_msgs::msg::Image,
    sensor_msgs::msg::Image>;
  using Synchronizer = message_filters::Synchronizer<SyncPolicy>;

  void onStereoImages(
    const sensor_msgs::msg::Image::ConstSharedPtr & left_msg,
    const sensor_msgs::msg::Image::ConstSharedPtr & right_msg)
  {
    // Convierte left_msg y right_msg a OpenCV 
    cv::Mat left_cv, right_cv;
    try{
      left_cv = cv_bridge::toCvShare(left_msg, "rgb8")->image;
      right_cv = cv_bridge::toCvShare(right_msg, "rgb8")->image;
    } catch (const cv_bridge::Exception & e) {
      RCLCPP_ERROR(this->get_logger(), "Failed to convert image: %s", e.what());
      return;
    }

    //Calcula el timestamp en segundos (double):
    double t_sec = left_msg->header.stamp.sec + left_msg->header.stamp.nanosec * 1e-9;
    const Sophus::SE3f Tcw = slam_->TrackStereo(left_cv, right_cv, t_sec);
    // Comprueba si el tracking está activo:
    // Invierte Tcw para pasar de "mundo visto desde cámara" a "cámara en el mundo":

    if (slam_->GetTrackingState() != ORB_SLAM3::Tracking::OK) {
      return;
    }
    const Sophus::SE3f Twc = Tcw.inverse();
    // Cambio de ejes óptico de ORB-SLAM3 (X derecha, Y abajo, Z adelante)
    // al marco estándar de ROS (X adelante, Y izquierda, Z arriba):

    Eigen::Matrix3f R_ros_opt;
    R_ros_opt << 0.0f,  0.0f, 1.0f,
                -1.0f,  0.0f, 0.0f,
                 0.0f, -1.0f, 0.0f;
    Eigen::Vector3f t_ros = R_ros_opt * Twc.translation();
    Eigen::Matrix3f R_ros = R_ros_opt * Twc.rotationMatrix() * R_ros_opt.transpose();
    Eigen::Quaternionf q_ros(R_ros); q_ros.normalize();


    nav_msgs::msg::Odometry odom_msg;
    odom_msg.header.stamp = left_msg->header.stamp;
    odom_msg.header.frame_id = "odom";
    odom_msg.child_frame_id = "camera_left_link";
    odom_msg.pose.pose.position.x = t_ros.x();
    odom_msg.pose.pose.position.y = t_ros.y();
    odom_msg.pose.pose.position.z = t_ros.z();
    odom_msg.pose.pose.orientation.x = q_ros.x();
    odom_msg.pose.pose.orientation.y = q_ros.y();
    odom_msg.pose.pose.orientation.z = q_ros.z();
    odom_msg.pose.pose.orientation.w = q_ros.w();
    odom_pub_->publish(odom_msg);
  }

  std::unique_ptr<ORB_SLAM3::System> slam_;
  rclcpp::Publisher<nav_msgs::msg::Odometry>::SharedPtr odom_pub_;
  message_filters::Subscriber<sensor_msgs::msg::Image> left_sub_;
  message_filters::Subscriber<sensor_msgs::msg::Image> right_sub_;
  std::shared_ptr<Synchronizer> sync_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<StereoOrbSlam3Node>();
  rclcpp::spin(node);
  node.reset();
  rclcpp::shutdown();
  return 0;
}