cmake_minimum_required(VERSION 3.8)
project(tfg_orbslam3)

# TODO 1: Fuerza el estándar C++17 (CMAKE_CXX_STANDARD 17, REQUIRED ON, EXTENSIONS OFF)
#         Exactamente igual que en tfg_ros2_core, para que coincida con cómo compilaste ORB-SLAM3.
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
# TODO 2: Haz find_package(... REQUIRED) de:
#   - Los paquetes ROS 2: ament_cmake, rclcpp, sensor_msgs, nav_msgs, geometry_msgs,
#                         message_filters, cv_bridge, tf2, tf2_ros
#   - Las 3 librerías externas que usa ORB-SLAM3 en sus cabeceras: Eigen3, OpenCV, Pangolin
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(message_filters REQUIRED)
find_package(cv_bridge REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)
set(ORB_SLAM3_ROOT "/opt/ORB_SLAM3")
find_package(Eigen3 REQUIRED)
find_package(OpenCV REQUIRED)
find_package(Pangolin REQUIRED)

# TODO 3: Usa include_directories(...) para añadir estas 5 rutas de cabeceras:
#   ${ORB_SLAM3_ROOT}
#   ${ORB_SLAM3_ROOT}/include
#   ${ORB_SLAM3_ROOT}/include/CameraModels
#   ${ORB_SLAM3_ROOT}/Thirdparty/Sophus
#   ${EIGEN3_INCLUDE_DIR}
include_directories(
    ${ORB_SLAM3_ROOT}
    ${ORB_SLAM3_ROOT}/include
    ${ORB_SLAM3_ROOT}/include/CameraModels
    ${ORB_SLAM3_ROOT}/Thirdparty/Sophus
    ${EIGEN3_INCLUDE_DIR}
)


# TODO 4: Declara el ejecutable 'stereo_orbslam3_node' a partir de 'src/stereo_orbslam3_node.cpp',
#         conéctale las dependencias ROS 2 con ament_target_dependencies(...),
#         y enlázale con target_link_libraries(stereo_orbslam3_node ...) estas librerías:
#           ${ORB_SLAM3_ROOT}/lib/libORB_SLAM3.so
#           ${ORB_SLAM3_ROOT}/Thirdparty/DBoW2/lib/libDBoW2.so
#           ${ORB_SLAM3_ROOT}/Thirdparty/g2o/lib/libg2o.so
#           ${OpenCV_LIBS}
#           ${Pangolin_LIBRARIES}
add_executable(stereo_orbslam3_node src/stereo_orbslam3_node.cpp)
ament_target_dependencies(stereo_orbslam3_node rclcpp sensor_msgs nav_msgs geometry_msgs message_filters cv_bridge tf2 tf2_ros)
target_link_libraries(stereo_orbslam3_node ${ORB_SLAM3_ROOT}/lib/libORB_SLAM3.so ${ORB_SLAM3_ROOT}/Thirdparty/DBoW2/lib/libDBoW2.so ${ORB_SLAM3_ROOT}/Thirdparty/g2o/lib/libg2o.so ${OpenCV_LIBS} ${Pangolin_LIBRARIES})


# TODO 5: Instala el target 'stereo_orbslam3_node' en lib/${PROJECT_NAME}
#         e instala los directorios 'config' y 'launch' en share/${PROJECT_NAME}.
install(TARGETS stereo_orbslam3_node DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY config launch DESTINATION share/${PROJECT_NAME})
ament_package()