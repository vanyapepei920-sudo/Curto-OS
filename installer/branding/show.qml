import QtQuick 2.12
Rectangle {
    color: "#11182b"
    function onActivate() { }
    function onLeave() { }
    Image {
        anchors.fill: parent
        anchors.margins: 12
        source: "welcome.png"
        fillMode: Image.PreserveAspectFit
        smooth: true
    }
}
