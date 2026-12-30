// SPDX-License-Identifier: GPL-3.0-or-later
// Photoshop desktop. Prepare an unsaved duplicate. Never save or paint on the input.
function cosFusionPreparePortrait() {
    if (!app.documents.length) throw Error("先打开合成工程，选中已抠好的人物层。");
    var src = app.activeDocument, person = src.activeLayer;
    var c = charIDToTypeID, s = stringIDToTypeID;
    var previous = app.displayDialogs, doc = null, ready = false;
    var title = "CF · 人物融图";
    function indexOfLayer(parent, layer) {
        for (var i = 0; i < parent.layers.length; i++) {
            if (parent.layers[i].id === layer.id) return i;
        }
        throw Error("找不到人物层，请单击图层缩略图后重试。");
    }
    function selectComposite() {
        var d = new ActionDescriptor(), ref = new ActionReference();
        ref.putEnumerated(c("Chnl"), c("Chnl"), c("RGB "));
        d.putReference(c("null"), ref);
        executeAction(c("slct"), d, DialogModes.NO);
    }
    function singleTarget() {
        var key = s("targetLayersIDs"), r = new ActionReference();
        r.putProperty(c("Prpr"), key);
        r.putEnumerated(c("Dcmn"), c("Ordn"), c("Trgt"));
        var d = executeActionGet(r);
        return !d.hasKey(key) || d.getList(key).count === 1;
    }
    if (src.mode !== DocumentMode.RGB ||
        (src.bitsPerChannel !== BitsPerChannelType.EIGHT && src.bitsPerChannel !== BitsPerChannelType.SIXTEEN))
        throw Error("请在 RGB 8 位或 16 位工作稿中运行。");
    if (!singleTarget() || person.typename !== "ArtLayer" || person.isBackgroundLayer ||
        (person.kind !== LayerKind.NORMAL && person.kind !== LayerKind.SMARTOBJECT) || person.grouped)
        throw Error("只选一层独立人物像素或智能对象，不要选背景、组或剪贴调整。");
    if (src.layers.length === 1 && person.parent.typename === "Document")
        throw Error("请先把透明人物放在场景上方，平面成片不能自动分离人物。");
    var indices = [], node = person;
    while (node.typename !== "Document") {
        if (!node.visible || node.allLocked || node.opacity === 0)
            throw Error("目标或父组已隐藏或锁定，请先检查人物所在的层级。");
        indices.unshift(indexOfLayer(node.parent, node));
        node = node.parent;
    }
    var b = person.bounds;
    if (b[2].as("px") <= b[0].as("px") || b[3].as("px") <= b[1].as("px"))
        throw Error("选中的层没有可见内容。");
    function put(layer, anchor, placement) {
        var parent = layer.parent;
        var at = indexOfLayer(parent, anchor), here = indexOfLayer(parent, layer);
        if ((placement === ElementPlacement.PLACEBEFORE && here !== at - 1) ||
            (placement === ElementPlacement.PLACEAFTER && here !== at + 1))
            layer.move(anchor, placement);
    }
    function empty(anchor, name, above, blend, clip) {
        doc.activeLayer = anchor;
        var l = anchor.parent.artLayers.add();
        l.name = name;
        put(l, anchor, above ? ElementPlacement.PLACEBEFORE : ElementPlacement.PLACEAFTER);
        if (l.grouped !== clip) l.grouped = clip;
        l.blendMode = blend;
        doc.activeLayer = l;
        return l;
    }
    function blackMask() {
        var ref = new ActionReference();
        ref.putEnumerated(c("Lyr "),c("Ordn"),c("Trgt"));
        var has = executeActionGet(ref).getBoolean(s("hasUserMask"));
        var d = new ActionDescriptor(), mask = new ActionReference();
        mask.putEnumerated(c("Chnl"), c("Chnl"), c("Msk "));
        if (!has) {
            d.putClass(c("Nw  "), c("Chnl"));
            d.putReference(c("At  "), mask);
            d.putEnumerated(c("Usng"), c("UsrM"), c("HdAl"));
            executeAction(c("Mk  "), d, DialogModes.NO);
        } else {
            d.putReference(c("null"), mask);
            executeAction(c("slct"), d, DialogModes.NO);
            var fill = new ActionDescriptor();
            fill.putEnumerated(c("Usng"),c("FlCn"),c("Blck"));
            fill.putUnitDouble(c("Opct"),c("#Prc"),100);
            fill.putEnumerated(c("Md  "),c("BlnM"),c("Nrml"));
            executeAction(c("Fl  "),fill,DialogModes.NO);
        }
        selectComposite();
    }
    function curve(anchor, name, lift) {
        doc.activeLayer = anchor;
        var m = new ActionDescriptor(), ref = new ActionReference();
        ref.putClass(c("AdjL"));
        m.putReference(c("null"),ref);
        var layer = new ActionDescriptor(), d = new ActionDescriptor(), ch = new ActionReference();
        var channels = new ActionList(), channel = new ActionDescriptor(), list = new ActionList();
        ch.putEnumerated(c("Chnl"), c("Chnl"), c("Cmps"));
        channel.putReference(c("Chnl"), ch);
        function point(x, y) {
            var p = new ActionDescriptor();
            p.putDouble(c("Hrzn"),x);
            p.putDouble(c("Vrtc"),y);
            list.putObject(c("Pnt "),p);
        }
        point(0,0); point(128,lift); point(255,255);
        channel.putList(c("Crv "),list);
        channels.putObject(c("CrvA"),channel);
        d.putList(c("Adjs"),channels);
        layer.putObject(c("Type"),c("Crvs"),d);
        m.putObject(c("Usng"),c("AdjL"),layer);
        executeAction(c("Mk  "),m,DialogModes.NO);
        var l = doc.activeLayer;
        l.name = name;
        if (!l.grouped) l.grouped = true;
        l.blendMode = BlendMode.LUMINOSITY;
        blackMask();
        return l;
    }
    try {
        app.displayDialogs = DialogModes.NO;
        doc = src.duplicate(title, false);
        app.activeDocument = doc;
        var root = doc;
        for (var j = 0; j < indices.length; j++) root = root.layers[indices[j]];
        if (root.typename !== "ArtLayer" || root.name !== person.name || root.kind !== person.kind)
            throw Error("副本中的图层无法对应，请检查人物所在位置。");
        doc.activeLayer = root;
        doc.selection.deselect();
        selectComposite();
        var parent = root.parent, idx = indexOfLayer(parent, root);
        var top = root, n;
        while (idx > 0) {
            n = parent.layers[idx-1];
            if (n.typename !== "ArtLayer" || !n.grouped) break;
            if (n.name.indexOf("CF · ") === 0) throw Error("这层上方已有融图辅助层，请直接使用。");
            top = n;
            idx--;
        }
        var contact = empty(root,"CF · 接触影",false,BlendMode.MULTIPLY,false);
        empty(contact,"CF · 延伸投影",false,BlendMode.MULTIPLY,false);
        top = curve(top,"CF · 人物压暗 · 白笔开蒙版",101);
        top = curve(top,"CF · 人物提亮 · 白笔开蒙版",155);
        top = empty(top,"CF · 环境反色",true,BlendMode.COLORBLEND,true);
        top = empty(top,"CF · 材质亮点",true,BlendMode.SCREEN,true);
        top = empty(top,"CF · 边缘修色",true,BlendMode.NORMAL,true);
        var i = indexOfLayer(parent,root), edge = indexOfLayer(parent,top);
        if (i - edge < 5 || parent.layers[i+1].id !== contact.id)
            throw Error("目标层级不适用，已停止。");
        for (j = edge; j < i; j++) if (!parent.layers[j].grouped)
            throw Error("剪贴链不完整，已停止。");
        doc.activeLayer = contact;
        ready = true;
        return doc;
    } finally {
        try {
            if (!ready && doc) doc.close(SaveOptions.DONOTSAVECHANGES);
            if (!ready) app.activeDocument = src;
        } finally {
            app.displayDialogs = previous;
        }
    }
}

// Interactive entry point
(function () {
    try { cosFusionPreparePortrait(); }
    catch (e) { alert("COS 场景重构系统\n" + e.message); }
}());
