"""What xmltodict's guide promises, as rules checked on many small documents: those that hold.

Copy this folder into xmltodict's own, then: python -m pytest rules
"""
import copy
import io
from collections import OrderedDict, UserDict

import pytest
import xmltodict
from documents import *
from testoor_inputs import for_all


@for_all(SHAPE + OPTIONS, tries=30000)
def test_parse_reads_the_document(steps, words, keep, cdata, lists, comments):
    t, o = tree(steps, words), options(keep, cdata, lists, comments)
    assert xmltodict.parse(xml(t), **o) == whole(t, o)


@for_all(SHAPE + OPTIONS + "; pretty one no|yes; short one no|yes", tries=30000)
def test_unparse_is_the_reverse_of_parse(steps, words, keep, cdata, lists, comments, pretty, short):
    if keep == "yes" and pretty == "yes":
        return  # the guide sets this pair apart
    o = options(keep, cdata, lists, comments)
    d = xmltodict.parse(xml(tree(steps, words)), **o)
    again = xmltodict.unparse(d, pretty=pretty == "yes", short_empty_elements=short == "yes")
    assert xmltodict.parse(again, **o) == d


@for_all(SHAPE + OPTIONS + "; cuts list 0..4 of int 0..60; kind one bytes|text|file", tries=30000)
def test_chunks_read_as_the_whole(steps, words, keep, cdata, lists, comments, cuts, kind):
    o, s = options(keep, cdata, lists, comments), xml(tree(steps, words))
    whole_ = s if kind == "text" else s.encode()
    ends = [0] + sorted(cuts) + [len(whole_)]
    chunks = [whole_[a:b] for a, b in zip(ends, ends[1:])] if max(ends) <= len(whole_) else [whole_]
    given = io.BytesIO(whole_) if kind == "file" else iter(chunks)
    assert xmltodict.parse(given, **o) == xmltodict.parse(s, **o)


@for_all(SHAPE + OPTIONS + "; depth int 1..3", tries=30000)
def test_streaming_gives_each_item_of_the_whole(steps, words, keep, cdata, lists, comments, depth):
    t, o, got, want = tree(steps, words), options(keep, cdata, lists, comments), [], []

    def walk(node, path):
        path = path + [(node.name, node.attrs or None)]
        if len(path) == depth:
            want.append((path, read(node, o)))
        else:
            for x in node.inside:
                if isinstance(x, Node):
                    walk(x, path)
    walk(t, [])
    left = xmltodict.parse(xml(t), item_depth=depth, item_callback=lambda p, i: got.append((list(p), i)) or True, **o)
    assert got == want
    assert left is None


@for_all(SHAPE + OPTIONS + "; encoding one utf-8|utf-16|iso-8859-1", tries=20000)
def test_encodings(steps, words, keep, cdata, lists, comments, encoding):
    o, s = options(keep, cdata, lists, comments), xml(tree(steps, words))
    d = xmltodict.parse(s, **o)
    assert xmltodict.parse(s, encoding=encoding, **o) == d
    out = io.BytesIO()
    xmltodict.unparse(d, output=out, encoding=encoding)
    assert xmltodict.parse(out.getvalue(), **o) == d


@for_all(SHAPE + OPTIONS, tries=20000)
def test_a_postprocessor_that_changes_nothing(steps, words, keep, cdata, lists, comments):
    o, s = options(keep, cdata, lists, comments), xml(tree(steps, words))
    assert xmltodict.parse(s, postprocessor=lambda path, k, v: (k, v), **o) == xmltodict.parse(s, **o)
    assert xmltodict.parse(s, dict_constructor=OrderedDict, **o) == xmltodict.parse(s, **o)


@for_all(SHAPE + OPTIONS, tries=20000)
def test_other_keys(steps, words, keep, cdata, lists, comments):
    o, s = options(keep, cdata, lists, comments), xml(tree(steps, words))
    k = {"attr_prefix": "!", "cdata_key": "$t", "comment_key": "%c"}
    d = xmltodict.parse(s, **k, **o)
    assert xmltodict.parse(xmltodict.unparse(d, **k), **k, **o) == d


@for_all(SHAPE+OPTIONS+"; forms list 0..4 of one plain|cdata|refs", tries=20000)
def test_forms_of_text(steps,words,keep,cdata,lists,comments,forms):
    t,o=tree(steps,words),options(keep,cdata,lists,comments)
    assert xmltodict.parse(xml2(t,list(forms)),**o)==whole(t,o)


@for_all(SHAPE+OPTIONS+"; forms list 0..4 of one plain|cdata|refs; cuts list 0..5 of int 0..70", tries=20000)
def test_separator_and_chunks(steps,words,keep,cdata,lists,comments,forms,cuts):
    o,s=options(keep,cdata,lists,comments),xml2(tree(steps,words),list(forms)).encode()
    ends=[0]+sorted(min(c,len(s)) for c in cuts)+[len(s)]
    assert xmltodict.parse(iter([s[a:b] for a,b in zip(ends,ends[1:])]),cdata_separator="|",**o)==xmltodict.parse(s,cdata_separator="|",**o)


@for_all(SHAPE+OPTIONS, tries=20000)
def test_without_attributes(steps,words,keep,cdata,lists,comments):
    t,o=tree(steps,words),options(keep,cdata,lists,comments)
    bare=xml(t)
    def clear(n):
        n.attrs={}
        for x in n.inside:
            if isinstance(x,Node): clear(x)
    d=xmltodict.parse(bare,xml_attribs=False,**o); clear(t)
    assert d==whole(t,o)


@for_all(SHAPE+"keep one no|yes; comments one no|yes; lists list 0..3 of one a|b|r|#text|#comment; cd list 0..3 of one a|b|r; depth int 0..3", tries=30000)
def test_names_or_callable(steps,words,keep,comments,lists,cd,depth):
    s=xml(tree(steps,words)); o=dict(strip_whitespace=keep=="no",process_comments=comments=="yes",item_depth=depth)
    def go(fl,fc):
        got=[]; r=xmltodict.parse(s,force_list=fl,force_cdata=fc,item_callback=lambda p,i: got.append((list(p),i)) or True,**o); return r,got
    assert go(tuple(lists),tuple(cd))==go(lambda path,k,v:k in lists,lambda path,k,v:k in cd)


@for_all(NS, tries=30000)
def test_namespaces_there_and_back(steps,words,default,on):
    root=Node("r"); open_=[root]; n=0
    for s in steps:
        if s=="end":
            if len(open_)>1: open_.pop()
        elif s[0]=="@": open_[-1].attrs[s[1:]]=words[n%len(words)]; n+=1
        elif s=="text": open_[-1].inside.append(("text",words[n%len(words)])); n+=1
        else:
            x=Node(s); open_[-1].inside.append(x); open_.append(x)
    decl=' xmlns:p="http://p" xmlns:q="urn:q"'+(' xmlns="http://d"' if default=="yes" else "")
    s=xml(root).replace("<r","<r"+decl,1)
    d=xmltodict.parse(s,process_namespaces=True)
    back=xmltodict.unparse(d,namespaces={"http://p":"p","urn:q":"q","http://d":""})
    assert xmltodict.parse(back,process_namespaces=True)==d
    m={"http://p":"P","urn:q":"q","http://d":None}
    d2=xmltodict.parse(s,process_namespaces=True,namespaces=m)
    assert set(str(d2))  # reads
    # without process_namespaces, the names as written come back
    plain=xmltodict.parse(s); assert xmltodict.parse(xmltodict.unparse(plain))==plain


@for_all('v list 0..4 of either int -3..3 or one true|none|1.5|bytes|"" or text 0..2 of "a <"; at one child|attr|text', tries=20000)
def test_python_values(v,at):
    real={"true":True,"none":None,"1.5":1.5,"bytes":b"b\xc3\xa9",'""':""}
    v=[real.get(x,x) for x in v]
    say=lambda x:"true" if x is True else "" if x is None else x.decode() if isinstance(x,bytes) else str(x)
    for x in v[:1]:
        d={"r":{"child":{"c":x},"attr":{"@c":x},"text":{"#text":x,"@k":"1"}}[at]}
        got=xmltodict.parse(xmltodict.unparse(d),strip_whitespace=False)["r"]
        want=say(x)
        assert got=={"child":{"c":want or None},"attr":{"@c":want},"text":{"@k":"1",**({"#text":want} if want else {})}}[at]
    if at=="child":
        got=xmltodict.parse(xmltodict.unparse({"r":{"c":v,"z":"1"}}),strip_whitespace=False,force_list=("c",))["r"]
        assert got.get("c",[])==[say(x) or None for x in v]


@for_all(SHAPE+OPTIONS+"; indent either int 0..3 or one tab|dots; newl one lf|crlf|none", tries=20000)
def test_pretty_changes_nothing(steps,words,keep,cdata,lists,comments,indent,newl):
    o=options("no",cdata,lists,comments); d=xmltodict.parse(xml(tree(steps,words)),**o)
    if d is None: return
    i={"tab":"\t","dots":"  \t"}.get(indent,indent)
    assert xmltodict.parse(xmltodict.unparse(d,pretty=True,indent=i,newl={"lf":"\n","crlf":"\r\n","none":""}[newl]),**o)==d


@for_all("before list 0..3 of text 1..2 of \"cd\"; after list 0..3 of text 1..2 of \"ef\"; pretty one no|yes; full one no|yes", tries=2000)
def test_comments_outside_the_root(before,after,pretty,full):
    s="".join("<!--%s-->"%c for c in before)+"<r><a>1</a></r>"+"".join("<!--%s-->"%c for c in after)
    d=xmltodict.parse(s,process_comments=True)
    assert d["r"]=={"a":"1"}
    out=xmltodict.unparse(d,pretty=pretty=="yes",full_document=full=="yes")
    assert xmltodict.parse(out,process_comments=True)==d
    c=d.get("#comment",[]); c=c if isinstance(c,list) else [c]
    assert c==before+after


@for_all(SHAPE+"depth int 1..3; stop int 1..4", tries=5000)
def test_a_false_answer_stops(steps,words,depth,stop):
    seen=[]
    def cb(p,i): seen.append(1); return len(seen)<stop
    n=[]; xmltodict.parse(xml(tree(steps,words)),item_depth=depth,item_callback=lambda p,i:n.append(1) or True)
    if len(n)>=stop:
        with pytest.raises(xmltodict.ParsingInterrupted): xmltodict.parse(xml(tree(steps,words)),item_depth=depth,item_callback=cb)
        assert len(seen)==stop
    else:
        xmltodict.parse(xml(tree(steps,words)),item_depth=depth,item_callback=cb); assert len(seen)==len(n)


@for_all(SHAPE+"comments one no|yes; keep one no|yes", tries=20000)
def test_postprocessor_drops(steps,words,comments,keep):
    t=tree(steps,words); o=options(keep,"no","no",comments)
    d=xmltodict.parse(xml(t),postprocessor=lambda p,k,v:None if k in("@k","b") else (k,v),**o)
    def drop(n):
        n.attrs.pop("k",None); n.inside=[x for x in n.inside if not(isinstance(x,Node) and x.name=="b")]
        for x in n.inside:
            if isinstance(x,Node): drop(x)
    drop(t); assert d==whole(t,o)


@for_all(SHAPE+OPTIONS, tries=20000)
def test_userdict_there_and_back(steps,words,keep,cdata,lists,comments):
    o,s=options(keep,cdata,lists,comments),xml(tree(steps,words))
    d=xmltodict.parse(s,dict_constructor=UserDict,**o)
    assert plain(d)==xmltodict.parse(s,**o)
    assert xmltodict.unparse(d)==xmltodict.unparse(xmltodict.parse(s,**o))


@for_all("text list 0..4 of one E|F|t|<a/>|<a>E</a>|<!--c-->; cuts list 0..4 of int 40..110; sep one no|yes; comments one no|yes", tries=20000)
def test_entities_and_chunks(text,cuts,sep,comments):
    s=DECL+"<r>"+"".join(text).replace("E","&e;").replace("F","&f;")+"</r>"; b=s.encode(); o=dict(disable_entities=False,process_comments=comments=="yes",cdata_separator="|" if sep=="yes" else "")
    ends=[0]+sorted(min(c,len(b)) for c in cuts)+[len(b)]
    d=xmltodict.parse(b,**o)
    assert xmltodict.parse(iter([b[x:y] for x,y in zip(ends,ends[1:])]),**o)==d
    flat=s.replace(DECL,"").replace("&e;","x &amp; y").replace("&f;","")
    assert d==xmltodict.parse(flat,**o)


@for_all("said one utf-8|iso-8859-1|utf-16|windows-1252; kind one str|chunks|bytes; w text 1..3 of \"aé€\"; cut int 0..80", tries=2000)
def test_the_declared_encoding(said,kind,w,cut):
    s='<?xml version="1.0" encoding="%s"?><r k="%s">%s</r>'%(said,w,w)
    if kind=="bytes":
        try: given=s.encode(said)
        except UnicodeEncodeError: return
    else: given=s if kind=="str" else iter([s[:cut],s[cut:]])
    assert xmltodict.parse(given)=={"r":{"@k":w,"#text":w}}


@for_all(NS+"; sep one space|hash|colon", tries=30000)
def test_another_namespace_separator(steps,words,default,on,sep):
    c={"space":" ","hash":"~","colon":":"}[sep]
    root,s=ns_doc(steps,words,default)
    d=xmltodict.parse(s,process_namespaces=True,namespace_separator=c)
    back=xmltodict.unparse(d,namespace_separator=c,namespaces={"http://p":"p","urn:q":"q","http://d":""})
    assert xmltodict.parse(back,process_namespaces=True,namespace_separator=c)==d
    # the same names, whatever the separator
    e=xmltodict.parse(s,process_namespaces=True)
    fix=lambda x:{(k if k.startswith("@xmlns") else k.replace(c,":") if c!=":" else k):fix(v) if k!="@xmlns" else v for k,v in x.items()} if isinstance(x,dict) else [fix(y) for y in x] if isinstance(x,list) else x
    if c!=":" : assert fix(d)==e


@for_all(NS+"; depth int 1..3", tries=30000)
def test_namespaces_in_streaming(steps,words,default,on,depth):
    root,s=ns_doc(steps,words,default); m={"http://p":"P","urn:q":"q","http://d":None}
    got=[]; xmltodict.parse(s,process_namespaces=True,namespaces=m,item_depth=depth,item_callback=lambda p,i:got.append(([n for n,_ in p],i)) or True)
    want=[]
    def name(n): return n.replace("p:","P:") 
    def walk(n,path):
        path=path+[name(n.name)]
        if len(path)==depth: want.append(path)
        else:
            for x in n.inside:
                if isinstance(x,Node): walk(x,path)
    walk(root,[]); assert [p for p,_ in got]==want


@for_all("rows list 0..3 of list 0..3 of either int 0..3 or text 0..1 of \"ab\"; pretty one no|yes", tries=5000)
def test_expand_iter(rows,pretty):
    got=xmltodict.parse(xmltodict.unparse({"r":{"p":rows}},expand_iter="c",pretty=pretty=="yes"),force_list=("p","c"))["r"]
    want=[{"c":[str(x) or None for x in row]} if row else None for row in rows]
    assert (got or {}).get("p",[])==want


@for_all(SHAPE+OPTIONS+"; depth int 1..3", tries=20000)
def test_streaming_postprocessor(steps,words,keep,cdata,lists,comments,depth):
    o,s=options(keep,cdata,lists,comments),xml(tree(steps,words)); a,b=[],[]
    f=lambda p,k,v:(k.upper(),v)
    xmltodict.parse(s,item_depth=depth,item_callback=lambda p,i:a.append(i) or True,postprocessor=f,**o)
    def up(x): return {k.upper():up(v) for k,v in x.items()} if isinstance(x,dict) else [up(y) for y in x] if isinstance(x,list) else x
    xmltodict.parse(s,item_depth=depth,item_callback=lambda p,i:b.append(i) or True,**o)
    assert a==[up(x) for x in b]


@for_all(SHAPE+"keep one no|yes; comments one no|yes", tries=20000)
def test_separator_joins_the_text_nodes(steps,words,keep,comments):
    t,o=tree(steps,words),options(keep,"no","no",comments)
    d=xmltodict.parse(xml(t),cdata_separator="|",**o)["r"]
    got=d.get("#text") if isinstance(d,dict) else d
    assert (got or "")==sep_read(t,o,"|")


@for_all(SHAPE+OPTIONS+"; pre one same|upper", tries=20000)
def test_preprocessor(steps,words,keep,cdata,lists,comments,pre):
    o=options(keep,cdata,lists,comments); d=xmltodict.parse(xml(tree(steps,words)),**o); before=copy.deepcopy(d)
    f=(lambda k,v:(k,v)) if pre=="same" else (lambda k,v:(k.upper(),v))
    out=xmltodict.unparse(d,preprocessor=f)
    assert d==before, "unparse changes what it is given"
    if pre=="same": assert out==xmltodict.unparse(d)
    else:
        up=lambda x:{(k if k[0] in "@#" else k.upper()):up(v) for k,v in x.items()} if isinstance(x,dict) else [up(y) for y in x] if isinstance(x,list) else x
        assert xmltodict.parse(out,**o)==up(d)


@for_all("s text 0..4 of \"a\t\n\r\x01\x0b\x7f\x85\u2028\ufffe\ud7ff😀]>&\"; at one attr|text|comment", tries=20000)
def test_any_character_comes_back_or_is_refused(s,at):
    d={"r":{"attr":{"@k":s},"text":{"@z":"1","#text":s},"comment":{"@z":"1","#comment":s}}[at]}
    try: out=xmltodict.unparse(d)
    except ValueError: 
        assert any(c in s for c in "\x01\x0b\ufffe"); return
    got=xmltodict.parse(out,strip_whitespace=False,process_comments=True)["r"]
    want={k:(v.replace("\r\n","\n").replace("\r","\n") if at=="comment" else v) for k,v in d["r"].items() if v or k[0]=="@"}
    assert got==want


@for_all(SHAPE+OPTIONS+"; short one no|yes; pretty one no|yes; to one str|text file|binary file|written twice", tries=10000)
def test_output(steps,words,keep,cdata,lists,comments,short,pretty,to):
    o=options(keep,cdata,lists,comments); d=xmltodict.parse(xml(tree(steps,words)),**o); k=dict(short_empty_elements=short=="yes",pretty=pretty=="yes")
    s=xmltodict.unparse(d,**k)
    f=io.BytesIO() if to=="binary file" else io.StringIO()
    assert xmltodict.unparse(d,output=f,**k) is None
    v=f.getvalue(); assert (v.decode() if isinstance(v,bytes) else v)==s


@for_all(SHAPE+OPTIONS+"; mixed one no|yes", tries=20000)
def test_lists_and_tuples(steps,words,keep,cdata,lists,comments,mixed):
    o=options(keep,cdata,lists,comments); d=xmltodict.parse(xml(tree(steps,words)),**o)
    tup=lambda x:{k:tup(v) if k not in("#comment","#text") else v for k,v in x.items()} if isinstance(x,dict) else tuple(tup(y) for y in x) if isinstance(x,list) else x
    assert xmltodict.unparse(tup(d))==xmltodict.unparse(d)
    assert xmltodict.unparse(tup(d),pretty=True)==xmltodict.unparse(d,pretty=True)
