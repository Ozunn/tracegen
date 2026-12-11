import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    property var rows: []
    property var categories: []
    property int selected: -1
    property int blackN: 0
    property int totalN: 0
    property int offset: 0
    property int pageSize: 80
    property string morphInfo: ""
    property string italianNote: ""
    property bool panelOpen: false

    focus: true

    function blFilterKey() {
        var t = blBox.currentText || "Tutte"
        if (t.indexOf("Blacklist") === 0) return "blacklisted"
        if (t.indexOf("Ammesse") === 0) return "allowed"
        return "all"
    }

    function kindKey() {
        var t = kindBox.currentText || "Solo italiane"
        if (t === "Tutte le tipologie") return ""
        if (t === "Solo italiane") return "italian_word"
        if (t === "Simboli") return "symbols"
        if (t === "Numeri") return "digits"
        if (t === "Emoticon") return "emoticons"
        if (t === "Speciali") return "special"
        if (t === "Non IT") return "non_italian"
        if (t === "Nomi propri") return "proper_names"
        if (t === "Prestiti EN") return "english_ish"
        return "italian_word"
    }

    function persist() {
        if (!bridge) return
        var form = selected >= 0 && selected < rows.length ? rows[selected].form : ""
        bridge.saveUiPrefs(JSON.stringify({
            vocab: {
                search: search.text,
                role: roleBox.currentText === "Tutti" ? "" : roleBox.currentText,
                selected_form: form,
                offset: page.offset,
                panel_open: page.panelOpen,
                bl_filter: blFilterKey(),
                kind: kindKey()
            }
        }))
    }

    function refresh() {
        if (!bridge) { rows = []; return }
        var role = roleBox.currentText === "Tutti" ? "" : roleBox.currentText
        var raw = JSON.parse(bridge.listVocabFiltered(
            role, search.text, page.pageSize, page.offset, blFilterKey(), kindKey()
        ))
        rows = raw.rows || []
        blackN = raw.blacklist_n || 0
        totalN = raw.forms_distinct || raw.n_matched_est || rows.length
        morphInfo = (raw.source || "Morph-it") + " · " + (raw.forms_distinct || "?") + " forme"
        italianNote = raw.italian_note || ""
        categories = raw.categories || []
        if (selected >= rows.length) selected = -1
        try {
            var st = JSON.parse(bridge.vocabStats())
            if (st.ok) {
                blackN = st.blacklist_n || blackN
                morphInfo = (st.source || "Morph-it") + " · " + (st.forms_distinct || totalN) + " forme"
                italianNote = st.italian_note || italianNote
                if ((st.categories || []).length) categories = st.categories
            }
        } catch (e) {}
    }

    function selectRow(i) {
        if (i < 0 || i >= rows.length) return
        selected = i
        list.forceActiveFocus()
        persist()
    }

    function moveSelection(delta) {
        if (rows.length === 0) return
        if (selected < 0) { selectRow(0); return }
        var ni = selected + delta
        if (ni < 0) {
            if (page.offset > 0) {
                page.offset = Math.max(0, page.offset - page.pageSize)
                refresh(); selectRow(Math.max(0, rows.length - 1))
            }
            return
        }
        if (ni >= rows.length) {
            if (rows.length >= page.pageSize) {
                page.offset += page.pageSize
                refresh(); selectRow(0)
            }
            return
        }
        selectRow(ni)
    }
    function toggleBlack(form, on) {
        bridge.setVocabList(form, on ? "blacklist" : "clear_black")
        refresh()
    }
    function runCategory(cid, enable) {
        bridge.setVocabList("", enable ? ("cat_on:" + cid) : ("cat_off:" + cid))
        refresh()
    }
    Keys.onPressed: (event) => {
        if (event.key === Qt.Key_Up) { moveSelection(-1); event.accepted = true }
        else if (event.key === Qt.Key_Down) { moveSelection(1); event.accepted = true }
        else if (event.key === Qt.Key_Left || event.key === Qt.Key_PageUp) {
            if (page.offset > 0) {
                page.offset = Math.max(0, page.offset - page.pageSize)
                refresh(); selectRow(0); persist()
            }
            event.accepted = true
        } else if (event.key === Qt.Key_Right || event.key === Qt.Key_PageDown) {
            if (rows.length >= page.pageSize) {
                page.offset += page.pageSize
                refresh(); selectRow(0); persist()
            }
            event.accepted = true
        } else if (event.key === Qt.Key_B && selected >= 0) {
            toggleBlack(rows[selected].form, true); event.accepted = true
        } else if (event.key === Qt.Key_U && selected >= 0) {
            toggleBlack(rows[selected].form, false); event.accepted = true
        } else if (event.key === Qt.Key_Escape && page.panelOpen) {
            page.panelOpen = false; event.accepted = true
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10

        RowLayout {
            Text {
                text: "Vocabolario"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            StatusChip { label: page.morphInfo || ""; tone: "accent" }
            StatusChip { label: "BL " + page.blackN; tone: page.blackN ? "fail" : "neutral" }
            IconButton { iconName: "refresh-cw"; tip: "Aggiorna"; onClicked: refresh() }
            IconButton {
                iconName: "panel-right-open"
                tip: "Apri / chiudi blacklist"
                primary: true
                checked: page.panelOpen
                onClicked: { page.panelOpen = !page.panelOpen; persist() }
            }
        }

        Text {
            text: "Default: solo forme italiane utili al libro. Morph-it include anche NPR/prestiti (filtrabili)."
                  + (page.italianNote ? (" " + page.italianNote) : "")
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        RowLayout {
            ComboBox {
                id: roleBox
                model: ["Tutti", "VERB", "ADV", "ADJ", "NOUN", "FUNC", "UNKNOWN"]
                Layout.preferredWidth: 120
                onActivated: { page.offset = 0; refresh(); persist() }
                background: Rectangle { radius: Theme.radius; color: Theme.input; border.color: Theme.border }
                contentItem: Text {
                    text: roleBox.displayText; color: Theme.text
                    verticalAlignment: Text.AlignVCenter; leftPadding: 10
                }
            }
            ComboBox {
                id: blBox
                model: ["Tutte le forme", "Blacklist", "Ammesse"]
                Layout.preferredWidth: 130
                onActivated: { page.offset = 0; refresh(); persist() }
                background: Rectangle { radius: Theme.radius; color: Theme.input; border.color: Theme.border }
                contentItem: Text {
                    text: blBox.displayText; color: Theme.text
                    verticalAlignment: Text.AlignVCenter; leftPadding: 10
                }
            }
            ComboBox {
                id: kindBox
                model: ["Tutte le tipologie", "Solo italiane", "Simboli", "Numeri", "Emoticon", "Speciali", "Non IT", "Nomi propri", "Prestiti EN"]
                Layout.preferredWidth: 150
                onActivated: { page.offset = 0; refresh(); persist() }
                background: Rectangle { radius: Theme.radius; color: Theme.input; border.color: Theme.border }
                contentItem: Text {
                    text: kindBox.displayText; color: Theme.text
                    verticalAlignment: Text.AlignVCenter; leftPadding: 10; elide: Text.ElideRight
                }
            }
            DarkField {
                id: search
                placeholderText: "Filtra forma o lemma…"
                Layout.fillWidth: true
                onTextChanged: { page.offset = 0; refresh(); persist() }
            }
            IconButton {
                iconName: "chevron-left"; tip: "Pagina precedente"; enabled: page.offset > 0
                onClicked: { page.offset = Math.max(0, page.offset - page.pageSize); refresh(); persist() }
            }
            Text { text: "da " + (page.offset + 1); color: Theme.textDim; font.pixelSize: 11 }
            IconButton {
                iconName: "chevron-right"; tip: "Pagina successiva"
                enabled: page.rows.length >= page.pageSize
                onClicked: { page.offset += page.pageSize; refresh(); persist() }
            }
        }

        SplitView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: Qt.Horizontal
            handle: Rectangle { implicitWidth: 4; color: Theme.border }

            Rectangle {
                SplitView.preferredWidth: parent.width * 0.42
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ListView {
                    id: list
                    anchors.fill: parent
                    anchors.margins: 6
                    clip: true
                    model: page.rows
                    focus: true
                    keyNavigationEnabled: false
                    Keys.onPressed: (event) => {
                        if (event.key === Qt.Key_Up) { page.moveSelection(-1); event.accepted = true }
                        else if (event.key === Qt.Key_Down) { page.moveSelection(1); event.accepted = true }
                    }
                    delegate: Rectangle {
                        required property var modelData
                        required property int index
                        width: list.width
                        height: 48
                        radius: 6
                        color: page.selected === index ? Theme.accentSoft : (index % 2 ? Theme.elevated : "transparent")
                        border.color: page.selected === index ? Theme.accent : "transparent"
                        MouseArea {
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: page.selectRow(index)
                        }
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 8
                            spacing: 6
                            Text {
                                text: modelData.form
                                color: Theme.text
                                font.pixelSize: 14
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                            }
                            StatusChip { label: modelData.role || "?"; tone: "neutral" }
                            StatusChip { visible: modelData.blacklisted; label: "BL"; tone: "fail" }
                            IconButton {
                                iconName: "ban"; iconSize: 15; tip: "Blacklist"; danger: true
                                implicitWidth: 28; implicitHeight: 28
                                onClicked: page.toggleBlack(modelData.form, true)
                            }
                            IconButton {
                                iconName: "shield-off"; iconSize: 15; tip: "Togli blacklist"
                                implicitWidth: 28; implicitHeight: 28
                                onClicked: page.toggleBlack(modelData.form, false)
                            }
                        }
                    }
                }
            }

            Rectangle {
                SplitView.fillWidth: true
                color: Theme.panel
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 8
                    Text {
                        text: page.selected >= 0 ? page.rows[page.selected].form : "Scheda parola"
                        color: Theme.text
                        font.pixelSize: 22
                        font.family: Theme.serifFont
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                    ScrollView {
                        id: detailScroll
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        contentWidth: availableWidth
                        Column {
                            width: detailScroll.availableWidth
                            spacing: 8
                            Text {
                                visible: page.selected >= 0
                                width: parent.width
                                wrapMode: Text.WordWrap
                                color: Theme.textDim
                                text: page.selected >= 0
                                      ? ("Ruolo " + page.rows[page.selected].role
                                         + " · lemmi: " + ((page.rows[page.selected].lemmas || []).join(", ") || "—")
                                         + " · tipi: " + ((page.rows[page.selected].kinds || []).join(", ") || "—")
                                         + "\nTag: " + ((page.rows[page.selected].tags || []).join(" · ") || "—"))
                                      : "Seleziona una forma a sinistra"
                            }
                            Text {
                                visible: page.selected >= 0 && !page.rows[page.selected].likely_italian
                                width: parent.width
                                wrapMode: Text.WordWrap
                                color: Theme.warn
                                text: "Attenzione: forma non tipicamente italiana (rumore/NPR/prestito)."
                            }
                        }
                    }
                    Text {
                        text: "Frecce = lista/pagine · B/U = blacklist · Esc = chiudi pannello"
                        color: Theme.textDim
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                    RowLayout {
                        visible: page.selected >= 0
                        IconButton {
                            iconName: "ban"; tip: "Blacklist"; danger: true
                            onClicked: page.toggleBlack(page.rows[page.selected].form, true)
                        }
                        IconButton {
                            iconName: "shield-off"; tip: "Togli blacklist"
                            onClicked: page.toggleBlack(page.rows[page.selected].form, false)
                        }
                        Item { Layout.fillWidth: true }
                        IconButton {
                            iconName: "scissors"; tip: "Vai a Spezza"
                            onClicked: bridge.goToStation(3, "")
                        }
                    }
                }
            }
        }
    }

    BlacklistDrawer {
        anchors.fill: parent
        open: page.panelOpen
        blackN: page.blackN
        categories: page.categories
        onCloseRequested: { page.panelOpen = false; persist() }
        onSeedRequested: { bridge.setVocabList("", "seed_noise"); refresh() }
        onClearRequested: { bridge.setVocabList("", "clear_all"); refresh() }
        onCategoryBan: (catId) => page.runCategory(catId, true)
        onCategoryAllow: (catId) => page.runCategory(catId, false)
    }

    Connections {
        target: bridge
        function onDataChanged() { refresh() }
        function onJobFinished(kind) { if (kind === "mix" || kind === "quality") refresh() }
    }
    Component.onCompleted: {
        kindBox.currentIndex = 1
        page.offset = 0
        page.panelOpen = false
        if (bridge) {
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).vocab || {}
                if (prefs.search) search.text = prefs.search
            } catch (e) {}
        }
        Qt.callLater(function () { refresh(); page.forceActiveFocus() })
    }
}
