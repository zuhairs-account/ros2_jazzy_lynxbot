cmake_minimum_required(VERSION 3.8)
project(lynxbot_config)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 1. Find core build tools
find_package(ament_cmake REQUIRED)

# 2. Install all your assets
# This command copies the folders from your source code to the
# install/share/lynxbot_config directory.
install(DIRECTORY
  config
  launch
  meshes
  models
  urdf
  worlds
  DESTINATION share/${PROJECT_NAME}
)

# 3. Finalize the package
ament_package()
