"""Small documents made from a list of steps, and what xmltodict should read in each: worked out here, never from the XML."""

SHAPE = "steps list 0..7 of one a|b|end|@k|@m|text|comment; words list 1..4 of text 0..3 of \"xé <&'\n\t\r]\"; "


class Node:
    """An element, as this file builds it: what xmltodict should read is worked out from it, never from the XML."""

    def __init__(self, name):
        self.name, self.attrs, self.inside = name, {}, []


def escape(s, quote=False):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\r", "&#13;")
    return s.replace("\n", "&#10;").replace("\t", "&#9;").replace('"', "&quot;") if quote else s


def tree(steps, words):
    root = Node("r")
    open_, n = [root], 0
    for s in steps:
        word = words[n % len(words)]
        if s in ("a", "b"):
            new = Node(s)
            open_[-1].inside.append(new)
            open_.append(new)
        elif s == "end":
            if len(open_) > 1:
                open_.pop()
        else:
            n += 1
            if s == "comment" and not strip(word):
                word = "c" + word  # an empty comment is dropped on the way back, and a test of xmltodict says so
            if s[0] == "@":
                open_[-1].attrs[s[1:]] = word
            else:
                open_[-1].inside.append((s, word))
    return root


def xml(node):
    out = "<" + node.name + "".join(' %s="%s"' % (k, escape(v, True)) for k, v in node.attrs.items()) + ">"
    for x in node.inside:
        out += xml(x) if isinstance(x, Node) else escape(x[1]) if x[0] == "text" else "<!--%s-->" % x[1].replace("\r", " ")
    return out + "</" + node.name + ">"


def strip(s):
    return s.strip(" \t\r\n")


def read(node, o):
    """what parse() should give for a node, with the options `o`"""
    d = {}

    def push(k, v):
        if k in d:
            if isinstance(d[k], list):
                d[k].append(v)
            else:
                d[k] = [d[k], v]
        else:
            d[k] = [v] if o.get("force_list") else v

    for k, v in node.attrs.items():
        d["@" + k] = v
    text = ""
    for x in node.inside:
        if isinstance(x, Node):
            push(x.name, read(x, o))
        elif x[0] == "text":
            text += x[1]
        elif o.get("process_comments"):
            c = x[1].replace("\r", " ")
            push("#comment", strip(c) if o.get("strip_whitespace", True) else c)
    if o.get("strip_whitespace", True):
        text = strip(text)
    if text and (d or o.get("force_cdata")):
        push("#text", text)
    return d or text or None


def whole(node, o):
    v = read(node, o)
    return {node.name: [v] if o.get("force_list") else v}


OPTIONS = "keep one no|yes; cdata one no|yes; lists one no|yes; comments one no|yes"


def options(keep, cdata, lists, comments):
    return {"strip_whitespace": keep == "no", "force_cdata": cdata == "yes", "force_list": lists == "yes" or None,
            "process_comments": comments == "yes"}


def xml2(node, forms):
    out="<"+node.name+"".join(' %s="%s"'%(k,escape(v,True)) for k,v in node.attrs.items())+">"
    for x in node.inside:
        if isinstance(x,Node): out+=xml2(x,forms)
        elif x[0]=="comment": out+="<!--%s-->"%x[1].replace("\r"," ")
        else:
            f=forms.pop(0) if forms else "plain"
            t=x[1]
            out+= "<![CDATA[%s]]>"%t if f=="cdata" and "\r" not in t else "".join("&#%d;"%ord(c) for c in t) if f=="refs" else escape(t)
    return out+"</"+node.name+">"


NS="steps list 0..7 of one a|b|end|p:a|p:b|q:a|@k|@p:k|@q:k|text; words list 1..3 of text 0..2 of \"x &\"; default one no|yes; on one root|inner"


def ns_doc(steps,words,default):
    root=Node("r"); open_=[root]; n=0
    for s in steps:
        if s=="end":
            if len(open_)>1: open_.pop()
        elif s[0]=="@": open_[-1].attrs[s[1:]]=words[n%len(words)]; n+=1
        elif s=="text": open_[-1].inside.append(("text",words[n%len(words)])); n+=1
        else:
            x=Node(s); open_[-1].inside.append(x); open_.append(x)
    decl=' xmlns:p="http://p" xmlns:q="urn:q"'+(' xmlns="http://d"' if default=="yes" else "")
    return root, xml(root).replace("<r","<r"+decl,1)


def plain(d):
    return {k: plain(v) for k,v in d.items()} if hasattr(d,"items") else [plain(x) for x in d] if isinstance(d,list) else d


DECL='<!DOCTYPE r [<!ENTITY e "x &#38;#38; y"><!ENTITY f "">]>'


def sep_read(node,o,sep):
    """guide: cdata_separator, "Separator string to join multiple text nodes": the text nodes that an element holds, one after another"""
    d=read(node,o)
    parts,cur=[], ""
    for x in node.inside:
        if isinstance(x,Node) or (x[0]=="comment" and o["process_comments"]):
            if cur: parts.append(cur)
            cur=""
        elif x[0]=="text": cur+=x[1]
    if cur: parts.append(cur)
    text=sep.join(parts)
    return strip(text) if o["strip_whitespace"] else text
