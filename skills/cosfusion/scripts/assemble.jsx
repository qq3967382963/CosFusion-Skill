// SPDX-License-Identifier: GPL-3.0-or-later
// Photoshop ExtendScript. The selected files are inputs only. The resulting document is unsaved.
function cosFusionAssemble(folder) {
    var previous = app.documents.length ? app.activeDocument : null;
    var originalDialogs = app.displayDialogs;
    var canvas = null, temp = null, succeeded = false;
    var paths = {}, existing = {}, i, key;
    var names = ["back", "mid", "shadow", "subject", "light", "front", "air"];
    function canonical(file) {
        return (file.resolve() || file).fsName.toLowerCase();
    }
    for (i = 0; i < app.documents.length; ++i) {
        try { existing[canonical(app.documents[i].fullName)] = true; } catch (unsaved) {}
    }
    for (i = 0; i < names.length; ++i) {
        key = names[i];
        var f = new File(folder.absoluteURI + "/" + key + ".png");
        if (!f.exists) continue;
        if (existing[canonical(f)]) throw Error("请先保存并关闭已打开的输入图层 " + f.name);
        paths[key] = f;
    }
    if (!paths.back || !paths.subject) throw Error("缺少 back.png 或 subject.png。");
    function sizeOf(doc) {
        return [doc.width.as("px"), doc.height.as("px")].join("x");
    }
    function openPlate(name) {
        var before = app.documents.length;
        var opened = app.open(paths[name]);
        if (app.documents.length !== before + 1) throw Error("输入文件已在使用 " + name);
        temp = opened;
        if (temp.mode !== DocumentMode.RGB) throw Error(name + " 应为 RGB PNG。");
        if (canvas && sizeOf(temp) !== sizeOf(canvas)) throw Error(name + " 与背景画布尺寸不同。");
    }
    function group(name) {
        var g = canvas.layerSets.add();
        g.name = name;
        return g;
    }
    function plate(key, parent, name) {
        if (!paths[key]) return null;
        openPlate(key);
        if (temp.bitsPerChannel !== canvas.bitsPerChannel) temp.bitsPerChannel = canvas.bitsPerChannel;
        var src = temp.activeLayer;
        var box = src.bounds;
        if (box[2].as("px") <= box[0].as("px") || box[3].as("px") <= box[1].as("px"))
            throw Error(key + " 全透明，请检查渲染可见性。");
        var x = box[0].as("px"), y = box[1].as("px");
        var copy = src.duplicate(canvas, ElementPlacement.PLACEATBEGINNING);
        temp.close(SaveOptions.DONOTSAVECHANGES);
        temp = null;
        app.activeDocument = canvas;
        copy.move(parent, ElementPlacement.INSIDE);
        var placed = copy.bounds;
        var dx = x - placed[0].as("px"), dy = y - placed[1].as("px");
        if (Math.abs(dx) > 0.01 || Math.abs(dy) > 0.01)
            copy.translate(UnitValue(dx, "px"), UnitValue(dy, "px"));
        copy.name = name;
        return copy;
    }
    try {
        app.displayDialogs = DialogModes.NO;
        openPlate("back");
        canvas = temp.duplicate("CosFusion");
        temp.close(SaveOptions.DONOTSAVECHANGES);
        temp = null;
        app.activeDocument = canvas;
        var base = canvas.activeLayer;
        if (base.isBackgroundLayer) base.isBackgroundLayer = false;
        base.name = "01 远景底图";
        if (paths.mid) plate("mid", group("02 中景"), "承托物");
        var person = group("03 主体与投影");
        plate("shadow", person, "接触影");
        var subject = plate("subject", person, "主体");
        var lighting = plate("light", person, "局部受光");
        if (lighting) lighting.grouped = true;
        if (paths.front) plate("front", group("04 前景"), "近处遮挡");
        if (paths.air) plate("air", group("05 气氛"), "薄雾");
        canvas.activeLayer = subject;
        succeeded = true;
        return canvas;
    } finally {
        try {
            if (temp) temp.close(SaveOptions.DONOTSAVECHANGES);
            if (!succeeded && canvas) canvas.close(SaveOptions.DONOTSAVECHANGES);
            if (!succeeded && previous) app.activeDocument = previous;
        } finally {
            app.displayDialogs = originalDialogs;
        }
    }
}

(function () {
    var chosen = Folder.selectDialog("选择含 back.png 和 subject.png 的分层目录");
    if (chosen) cosFusionAssemble(chosen);
}());
