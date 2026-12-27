"""Five rules that are false on xmltodict 1.1.1, each with a pull request waiting: its number is above the rule."""
import copy
import io
from collections import OrderedDict, UserDict

import pytest
import xmltodict
from documents import *
from testoor_inputs import for_all


# 478
@for_all(SHAPE+OPTIONS, tries=20000)
def test_paths_name_the_ancestors(steps,words,keep,cdata,lists,comments):
    t,seen=tree(steps,words),[]
    o=options(keep,"no","no",comments); o.pop("force_list")
    xmltodict.parse(xml(t),force_list=lambda path,k,v: seen.append(([n for n,_ in path],k)) or False,**o)
    known=set()
    def walk(n,up):
        known.add((tuple(up),n.name))
        for x in n.inside:
            if isinstance(x,Node): walk(x,up+[n.name])
        known.update({(tuple(up+[n.name]),"#text"),(tuple(up+[n.name]),"#comment")})
    walk(t,[])
    assert [x for x in seen if (tuple(x[0]),x[1]) not in known]==[]


# 418, 424
@for_all("n text 1..3 of \"a1.-_é·:<>/='& \"; at one element|attribute", tries=20000)
def test_a_name_is_right_or_refused(n,at):
    d={n:None} if at=="element" else {"r":{"@"+n:"v"}}
    try: out=xmltodict.unparse(d)
    except ValueError: return
    assert xmltodict.parse(out)==d


# 479
@for_all(SHAPE+OPTIONS+"; depth int 1..3", tries=20000)
def test_a_changed_value_in_streaming(steps,words,keep,cdata,lists,comments,depth):
    """guide: postprocessor, "Function to modify parsed items": the same in streaming as in the whole"""
    o,s=options(keep,cdata,lists,comments),xml(tree(steps,words)); a=[]
    f=lambda p,k,v:(k,v+"!" if isinstance(v,str) else v)
    xmltodict.parse(s,item_depth=depth,item_callback=lambda p,i:a.append((len(p),i)) or True,postprocessor=f,**o)
    whole_=xmltodict.parse(s,postprocessor=f,**o); b=[]
    t=tree(steps,words)
    def walk(n,v,d):
        v=v if isinstance(v,list) else [v]
        return v
    def items(n,vals,d):
        if d==depth: b.append((d,vals)); return
        kids={}
        for x in n.inside:
            if isinstance(x,Node):
                k=kids.get(x.name,0); kids[x.name]=k+1
                held=vals[x.name]; items(x,held[k] if isinstance(held,list) else held,d+1)
    items(t,whole_["r"][0] if isinstance(whole_["r"],list) else whole_["r"],1)
    assert a==b


# 472
@for_all(SHAPE+OPTIONS+"; depth int 1..3", tries=20000)
def test_a_path_that_is_kept(steps,words,keep,cdata,lists,comments,depth):
    o,s=options(keep,cdata,lists,comments),xml(tree(steps,words)); kept,then=[],[]
    xmltodict.parse(s,item_depth=depth,item_callback=lambda p,i:(kept.append(p),then.append(list(p))) and True,**o)
    assert kept==then


# 459
@for_all(SHAPE+OPTIONS+"; value one list|dict", tries=20000)
def test_a_postprocessor_that_gives_a_list(steps,words,keep,cdata,lists,comments,value):
    """each element of the name k gives one more value: a list given for one is that one's value"""
    o=options(keep,"no","no","no"); t=tree(steps,words)
    d=xmltodict.parse(xml(t),postprocessor=lambda p,k,v:(k,[1,2]) if k=="b" else (k,v),**o)
    def count(n,v):
        names=[x.name for x in n.inside if isinstance(x,Node)].count("b")
        if names==1: assert v["b"]==[1,2]
        if names==2: assert v["b"]==[[1,2],[1,2]]
    if isinstance(d["r"],dict): count(t,d["r"])
