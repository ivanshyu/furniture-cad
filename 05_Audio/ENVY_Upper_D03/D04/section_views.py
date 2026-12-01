"""D04 local machining views. Unfolded XY views and XZ rear face on separate DXF layers."""
from pathlib import Path
import tempfile
import ezdxf, cadquery as cq
from ezdxf.addons import Importer
from ezdxf import bbox
P=Path(__file__).resolve().parent
for name,levels in [('W01_UPPER',[('XY',62),('XY',89),('XY',96),('XZ',1.5),('XZ',4),('XZ',8),('XZ',328.5),('XZ',318)]),('W02_LOWER',[('XY',4),('XY',12),('XY',34),('XZ',5)])]:
    s=cq.importers.importStep(str(P/(name+'.step'))).val()
    doc=ezdxf.new('R2010');doc.units=4
    for i,(orient,pos) in enumerate(levels):
        sh=s if orient=='XY' else s.rotate((0,0,0),(1,0,0),-90)
        sec=cq.Workplane('XY').newObject([sh]).section(pos if orient=='XY' else -pos)
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'section.dxf';cq.exporters.export(sec,str(f))
            inp=ezdxf.readfile(f);layer=f'{orient}_{pos:g}mm'
            doc.layers.new(layer,dxfattribs={'color':i+1})
            # Each section is a standalone full-size view; turn on only one layer at a time.
            imp=Importer(inp,doc);old=len(doc.modelspace());imp.import_modelspace();imp.finalize()
            for e in list(doc.modelspace())[old:]:e.dxf.layer=layer
            if i:doc.layers.get(layer).off()
    target=P/(name+'-sections.dxf');doc.saveas(target)
    ck=ezdxf.readfile(target);assert ck.units==4 and not ck.audit().errors
