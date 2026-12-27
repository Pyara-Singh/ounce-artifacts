import stim, pymatching, stimcirq, stimflow, numpy as np
c=stim.Circuit.generated("surface_code:rotated_memory_z",distance=3,rounds=5,after_clifford_depolarization=0.01)
d=c.detector_error_model(decompose_errors=True)
dets,obs=c.compile_detector_sampler(seed=7).sample(2000,separate_observables=True)
p=pymatching.Matching.from_detector_error_model(d).decode_batch(dets)
print(stim.__version__, pymatching.__version__, int(dets.sum()), int((p[:,0]!=obs[:,0]).sum()))
