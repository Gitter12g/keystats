import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import keystats

Window {
    id: root
    width: 390
    height: 650
    minimumWidth: 390
    minimumHeight: 500
    visible: true
    title: qsTr("Key & Mouse Stat")
    color: "#000000"

    KeyCounter {
        id: counter
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 6
        spacing: 4

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 70
            radius: 6
            color: "#0a0a0a"

            ColumnLayout {
                anchors.fill: parent
                anchors.leftMargin: 10
                anchors.rightMargin: 10
                anchors.topMargin: 6
                anchors.bottomMargin: 6
                spacing: 4

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Text {
                        text: "Key & Mouse Stat"
                        color: "#e0e0e0"
                        font.pixelSize: 16
                        font.bold: true
                    }

                    Item { Layout.fillWidth: true }

                    Rectangle {
                        width: 10; height: 10; radius: 5
                        color: counter.recording ? "#00ff66" : "#ff4444"
                    }

                    Text {
                        text: counter.recording ? "REC" : "STOP"
                        color: counter.recording ? "#00ff66" : "#ff4444"
                        font.pixelSize: 13
                        font.bold: true
                    }

                    Text {
                        text: counter.elapsedTimeFormatted
                        color: "#ff8c00"
                        font.pixelSize: 16
                        font.family: "Consolas"
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Item { Layout.fillWidth: true }

                    Button {
                        text: counter.recording ? "Stop" : "Start"
                        focusPolicy: Qt.NoFocus
                        implicitWidth: 64
                        implicitHeight: 28
                        onClicked: counter.recording ? counter.stopRecording() : counter.startRecording()
                        background: Rectangle {
                            radius: 4
                            color: parent.hovered
                                ? (counter.recording ? "#cc3333" : "#cc6600")
                                : (counter.recording ? "#ff4444" : "#ff8c00")
                            Behavior on color { ColorAnimation { duration: 100 } }
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "#000000"
                            font.pixelSize: 13
                            font.bold: true
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                    }

                    Button {
                        text: "Clear"
                        focusPolicy: Qt.NoFocus
                        implicitWidth: 56
                        implicitHeight: 28
                        onClicked: counter.clearData()
                        background: Rectangle {
                            radius: 4
                            color: parent.hovered ? "#cc3333" : "#ff4444"
                            Behavior on color { ColorAnimation { duration: 100 } }
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "#000000"
                            font.pixelSize: 13
                            font.bold: true
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                    }

                    Button {
                        text: "Save"
                        focusPolicy: Qt.NoFocus
                        implicitWidth: 56
                        implicitHeight: 28
                        onClicked: counter.saveData()
                        background: Rectangle {
                            radius: 4
                            color: parent.hovered ? "#228833" : "#33aa44"
                            Behavior on color { ColorAnimation { duration: 100 } }
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "#000000"
                            font.pixelSize: 13
                            font.bold: true
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                    }

                    Button {
                        text: "\u2699"
                        focusPolicy: Qt.NoFocus
                        implicitWidth: 32
                        implicitHeight: 28
                        onClicked: settingsDialog.open()
                        background: Rectangle {
                            radius: 4
                            color: parent.hovered ? "#333333" : "#222222"
                            Behavior on color { ColorAnimation { duration: 100 } }
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "#e0e0e0"
                            font.pixelSize: 15
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                    }
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: 6
            color: "#0a0a0a"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 8
                spacing: 4

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 6

                    Text {
                        text: "Keyboard"
                        color: "#e0e0e0"
                        font.pixelSize: 15
                        font.bold: true
                    }

                    Item { Layout.fillWidth: true }

                    Rectangle {
                        radius: 4
                        color: "#141414"
                        implicitWidth: totalLabel.implicitWidth + 12
                        implicitHeight: 22
                        Text {
                            id: totalLabel
                            anchors.centerIn: parent
                            text: "Total: " + counter.keyboardTotalCount
                            color: "#ff8c00"
                            font.pixelSize: 13
                            font.bold: true
                        }
                    }

                    Rectangle {
                        radius: 4
                        color: "#141414"
                        implicitWidth: uniqueLabel.implicitWidth + 12
                        implicitHeight: 22
                        Text {
                            id: uniqueLabel
                            anchors.centerIn: parent
                            text: "Keys: " + counter.uniqueKeys
                            color: "#909090"
                            font.pixelSize: 13
                            font.bold: true
                        }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 24
                    radius: 4
                    color: "#141414"

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 8
                        anchors.rightMargin: 8

                        Text {
                            Layout.preferredWidth: 44
                            text: "Key"
                            color: "#909090"
                            font.bold: true
                            font.pixelSize: 13
                            horizontalAlignment: Text.AlignHCenter
                        }
                        Text {
                            Layout.preferredWidth: 44
                            text: "Cnt"
                            color: "#909090"
                            font.bold: true
                            font.pixelSize: 13
                            horizontalAlignment: Text.AlignHCenter
                        }
                        Rectangle {
                            Layout.preferredWidth: 3
                            Layout.fillHeight: true
                            color: "#1a1a1a"
                        }
                        Item { Layout.fillWidth: true; Layout.maximumWidth: 60 }
                        Text {
                            Layout.preferredWidth: 50
                            text: "%"
                            color: "#909090"
                            font.bold: true
                            font.pixelSize: 13
                            horizontalAlignment: Text.AlignHCenter
                        }
                    }
                }

                ListView {
                    id: keyList
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    model: counter.keyData
                    clip: true
                    spacing: 1

                    ScrollBar.vertical: ScrollBar {
                        policy: ScrollBar.AsNeeded
                        contentItem: Rectangle {
                            implicitWidth: 6
                            radius: 3
                            color: "#333333"
                        }
                    }

                    delegate: Rectangle {
                        width: keyList.width - 16
                        height: 26
                        radius: 3
                        color: index % 2 === 0 ? "#0a0a0a" : "#111111"

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 8
                            anchors.rightMargin: 8

                            Rectangle {
                                Layout.preferredWidth: 50
                                Layout.preferredHeight: 20
                                radius: 3
                                color: "#141414"
                                Text {
                                    anchors.centerIn: parent
                                    text: modelData.name
                                    color: "#ff8c00"
                                    font.pixelSize: 12
                                    font.bold: true
                                }
                            }
                            Item { Layout.preferredWidth: 4 }
                            Text {
                                Layout.preferredWidth: 50
                                text: modelData.count
                                color: "#e0e0e0"
                                font.pixelSize: 14
                                font.bold: true
                                horizontalAlignment: Text.AlignRight
                                font.family: "Consolas"
                            }
                            Rectangle {
                                Layout.preferredWidth: 3
                                Layout.fillHeight: true
                                color: "#1a1a1a"
                            }

                            Rectangle {
                                Layout.fillWidth: true
                                Layout.preferredHeight: 4
                                Layout.maximumWidth: 60
                                radius: 2
                                color: "#1a1a1a"
                                Rectangle {
                                    anchors.left: parent.left
                                    anchors.top: parent.top
                                    anchors.bottom: parent.bottom
                                    radius: 2
                                    color: "#ff8c00"
                                    width: {
                                        var maxCount = counter.keyData.length > 0 ? counter.keyData[0].count : 1
                                        return parent.width * (modelData.count / Math.max(maxCount, 1))
                                    }
                                    Behavior on width { NumberAnimation { duration: 150 } }
                                }
                            }

                            Text {
                                Layout.preferredWidth: 52
                                text: modelData.frequency.toFixed(1)
                                color: "#909090"
                                font.pixelSize: 14
                                font.bold: true
                                horizontalAlignment: Text.AlignRight
                                font.family: "Consolas"
                            }
                        }
                    }
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 120
            Layout.maximumHeight: 140
            radius: 6
            color: "#0a0a0a"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 8
                spacing: 6

                Text {
                    text: "Mouse"
                    color: "#e0e0e0"
                    font.pixelSize: 15
                    font.bold: true
                }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    spacing: 16

                    RowLayout {
                        spacing: 6
                        Rectangle {
                            width: 28; height: 28; radius: 14
                            color: "#ff8c00"
                            Text {
                                anchors.centerIn: parent
                                text: "L"
                                color: "#000000"
                                font.pixelSize: 14
                                font.bold: true
                            }
                        }
                        ColumnLayout {
                            spacing: 0
                            Text {
                                text: counter.mouseLeftCount
                                color: "#e0e0e0"
                                font.pixelSize: 19
                                font.bold: true
                                font.family: "Consolas"
                            }
                            Text {
                                text: counter.mouseLeftFreq.toFixed(1)
                                color: "#ff8c00"
                                font.pixelSize: 12
                            }
                        }
                    }

                    RowLayout {
                        spacing: 6
                        Rectangle {
                            width: 28; height: 28; radius: 14
                            color: "#909090"
                            Text {
                                anchors.centerIn: parent
                                text: "M"
                                color: "#000000"
                                font.pixelSize: 14
                                font.bold: true
                            }
                        }
                        ColumnLayout {
                            spacing: 0
                            Text {
                                text: counter.mouseMiddleCount
                                color: "#e0e0e0"
                                font.pixelSize: 19
                                font.bold: true
                                font.family: "Consolas"
                            }
                            Text {
                                text: counter.mouseMiddleFreq.toFixed(1)
                                color: "#909090"
                                font.pixelSize: 12
                            }
                        }
                    }

                    RowLayout {
                        spacing: 6
                        Rectangle {
                            width: 28; height: 28; radius: 14
                            color: "#ff4444"
                            Text {
                                anchors.centerIn: parent
                                text: "R"
                                color: "#000000"
                                font.pixelSize: 14
                                font.bold: true
                            }
                        }
                        ColumnLayout {
                            spacing: 0
                            Text {
                                text: counter.mouseRightCount
                                color: "#e0e0e0"
                                font.pixelSize: 19
                                font.bold: true
                                font.family: "Consolas"
                            }
                            Text {
                                text: counter.mouseRightFreq.toFixed(1)
                                color: "#ff4444"
                                font.pixelSize: 12
                            }
                        }
                    }

                    Item { Layout.fillWidth: true }

                    ColumnLayout {
                        spacing: 0
                        Text {
                            text: "Total"
                            color: "#909090"
                            font.pixelSize: 12
                        }
                        Text {
                            text: counter.mouseTotalCount
                            color: "#e0e0e0"
                            font.pixelSize: 23
                            font.bold: true
                            font.family: "Consolas"
                        }
                    }
                }
            }
        }
    }

    Dialog {
        id: settingsDialog
        title: "Settings"
        modal: true
        standardButtons: Dialog.Close

        ColumnLayout {
            spacing: 14

            RowLayout {
                spacing: 10
                Text {
                    text: "\u5f00\u673a\u542f\u52a8"
                    color: "#e0e0e0"
                    font.pixelSize: 15
                }
                Item { Layout.fillWidth: true }
                Switch {
                    checked: counter.autoStartup
                    onToggled: counter.setAutoStartup(checked)
                }
            }

            RowLayout {
                spacing: 10
                Text {
                    text: "\u7f6e\u4e8e\u9876\u5c42"
                    color: "#e0e0e0"
                    font.pixelSize: 15
                }
                Item { Layout.fillWidth: true }
                Switch {
                    checked: counter.alwaysOnTop
                    onToggled: counter.setAlwaysOnTop(checked)
                }
            }
        }
    }

    Popup {
        id: savePopup
        property string text: ""
        modal: false
        x: (parent.width - width) / 2
        y: parent.height - 80
        background: Rectangle {
            radius: 6
            color: "#33aa44"
        }
        contentItem: Text {
            text: savePopup.text
            color: "#000000"
            font.pixelSize: 15
            font.bold: true
            horizontalAlignment: Text.AlignHCenter
        }
        Timer {
            id: saveTimer
            interval: 2000
            onTriggered: savePopup.close()
        }
    }

    Connections {
        target: counter
        function onSaveSuccess() {
            savePopup.text = "\u4fdd\u5b58\u6210\u529f"
            savePopup.open()
            saveTimer.restart()
        }
        function onSaveFailed(reason) {
            savePopup.text = "\u4fdd\u5b58\u5931\u8d25: " + reason
            savePopup.open()
            saveTimer.restart()
        }
    }
}
