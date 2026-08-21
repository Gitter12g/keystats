cmake_minimum_required(VERSION 3.16)

project(keystats VERSION 0.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(QT_QML_GENERATE_QMLLS_INI ON)

find_package(Qt6 REQUIRED COMPONENTS Quick Widgets)

qt_standard_project_setup(REQUIRES 6.8)

include(FetchContent)
FetchContent_Declare(
    QXlsx
    GIT_REPOSITORY https://github.com/QtExcel/QXlsx.git
    GIT_TAG        v1.5.0
    SOURCE_SUBDIR  QXlsx
)
FetchContent_MakeAvailable(QXlsx)

qt_add_executable(appkeystats
    main.cpp
    keycounter.cpp
    xlsxmanager.cpp
    app.rc
)

qt_add_qml_module(appkeystats
    URI keystats
    QML_FILES
        Main.qml
    SOURCES
        keycounter.h
        daystats.h
        xlsxmanager.h
)

set_target_properties(appkeystats PROPERTIES
    MACOSX_BUNDLE_BUNDLE_VERSION ${PROJECT_VERSION}
    MACOSX_BUNDLE_SHORT_VERSION_STRING ${PROJECT_VERSION_MAJOR}.${PROJECT_VERSION_MINOR}
    MACOSX_BUNDLE TRUE
    WIN32_EXECUTABLE TRUE
)

target_link_libraries(appkeystats
    PRIVATE Qt6::Quick Qt6::Widgets QXlsx::QXlsx
)

install(TARGETS appkeystats
    BUNDLE DESTINATION .
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)
