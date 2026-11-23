"""Axis visibility on actual STEP-derived tessellations, voxel-centre resolution 1 mm."""
import cadquery as cq
import numpy as np,vtk,json
from scipy import ndimage
from vtk.util.numpy_support import vtk_to_numpy
from pathlib import Path
P=Path(__file__).resolve().parent
summary={}
for name,z0,h in [('W01_UPPER',60,40),('W02_LOWER',0,39)]:
    obj=cq.importers.importStep(str(P/(name+'.step'))).val()
    pd=obj.toVtkPolyData(.04)
    clean=vtk.vtkCleanPolyData();clean.SetInputData(pd);clean.Update()
    stencil=vtk.vtkPolyDataToImageStencil();stencil.SetInputConnection(clean.GetOutputPort())
    stencil.SetOutputOrigin(.5,.5,z0+.5);stencil.SetOutputSpacing(1,1,1);stencil.SetOutputWholeExtent(0,329,0,331,0,h-1);stencil.Update()
    img=vtk.vtkImageStencilToImage();img.SetInputConnection(stencil.GetOutputPort());img.SetInsideValue(1);img.SetOutsideValue(0);img.SetOutputScalarTypeToUnsignedChar();img.Update()
    occupied=vtk_to_numpy(img.GetOutput().GetPointData().GetScalars()).reshape(h,332,330).astype(bool)
    failed=~occupied
    for axis in (0,1):
        failed &= np.maximum.accumulate(occupied,axis=axis)
        failed &= np.flip(np.maximum.accumulate(np.flip(occupied,axis=axis),axis=axis),axis=axis)
    summary[name]={'empty_voxels':int((~occupied).sum()),'hidden':int(failed.sum()),'examples_zyx':np.argwhere(failed)[:10].tolist()}
    # Flat cylindrical cutter envelopes. The exposed stock faces have free space outside.
    # Tool radius is rounded conservatively to occupied voxel centres. No holder/fixture model.
    covered=np.zeros_like(occupied)
    for axis,tools in [(0,[(3,32),(2,22),(1,12)]),(1,[(3,22),(2,20),(1,19)])]:
        air=np.pad(np.moveaxis(~occupied,axis,0),((0,0),(4,4),(4,4)),constant_values=True)
        accessible=np.zeros_like(air)
        for radius,reach in tools:
            u,v=np.mgrid[-radius:radius+1,-radius:radius+1]
            disc=(u*u+v*v<=radius*radius)[None,:,:]
            centres=ndimage.binary_erosion(air,structure=disc,border_value=1)
            for reverse in (False,True):
                rows=centres[::-1] if reverse else centres
                depth=min(reach,len(rows))
                path=np.logical_and.accumulate(rows[:depth],axis=0)
                swept=ndimage.binary_dilation(path,structure=disc)
                dest=accessible[::-1] if reverse else accessible
                dest[:depth]|=swept
        covered|=np.moveaxis(accessible[:,4:-4,4:-4],0,axis)
    remain=~occupied & ~covered
    summary[name]['cylindrical_sweep_uncovered']=int(remain.sum())
    summary[name]['sweep_examples_zyx']=np.argwhere(remain)[:16].tolist()
    labels,n=ndimage.label(remain)
    summary[name]['residual_boxes_zyx']=[[[a.start,a.stop] for a in reg] for reg in ndimage.find_objects(labels)]
print(summary)
(P/'CNC-access.json').write_text(json.dumps(summary,indent=2))
