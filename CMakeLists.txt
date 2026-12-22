cmake_minimum_required(VERSION 3.22)
project(IdleMouse VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS Core Qml)
find_package(KF6IdleTime REQUIRED)

# Output directory directly inside the plasmoid package so it loads without root privileges
set(IDLEMOUSE_QML_PLUGIN_DIR "${CMAKE_SOURCE_DIR}/plasmoid/contents/ui/idletime")

add_library(idlemouseplugin SHARED
    plugin/idlemonitor.h
    plugin/idlemonitor.cpp
    plugin/plugin.h
    plugin/plugin.cpp
)

target_link_libraries(idlemouseplugin PRIVATE
    Qt6::Core
    Qt6::Qml
    KF6::IdleTime
)

set_target_properties(idlemouseplugin PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${IDLEMOUSE_QML_PLUGIN_DIR}"
)

add_custom_command(TARGET idlemouseplugin POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
        "${CMAKE_SOURCE_DIR}/plugin/qmldir"
        "${IDLEMOUSE_QML_PLUGIN_DIR}/qmldir"
    COMMENT "Copying qmldir into plasmoid/contents/ui/idletime"
)

option(BUILD_TESTING "Build unit tests" ON)
if(BUILD_TESTING)
    find_package(Qt6 QUIET COMPONENTS Test Gui)
    if(Qt6Test_FOUND AND Qt6Gui_FOUND)
        enable_testing()
        add_executable(tst_idlemonitor
            tests/tst_idlemonitor.cpp
            plugin/idlemonitor.h
            plugin/idlemonitor.cpp
        )
        target_include_directories(tst_idlemonitor PRIVATE "${CMAKE_SOURCE_DIR}/plugin")
        target_link_libraries(tst_idlemonitor PRIVATE
            Qt6::Core
            Qt6::Gui
            Qt6::Test
            KF6::IdleTime
        )
        add_test(NAME tst_idlemonitor COMMAND tst_idlemonitor)
    endif()
endif()
