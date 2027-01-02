#pragma once
// The only change to the operational cell. Source and destination are
// separate snapshots. The F/G identity, scores and labels are unknown here.
bool contactLeak=false;
// Optional counterfactual replacement for one read, always null in operation.
const Head* leakDonor=nullptr;
void nextVoltage(Vec& z,const float* u,float strength,const Head& active){
    const Vec before=z;
    advanceState(z,u,strength);
    if(!contactLeak)return;
    const Head& source=leakDonor?*leakDonor:active;
    for(int i=0;i<DIM;i++){
        float r=source.R[i%4][i];
        float q=min(1.f,max(0.f,r));
        z[i]-=(.25f*q)*before[i];
        if(!isfinite(z[i])||!isfinite(r))throw NonFinite{};
        audit.peak=max(audit.peak,abs(z[i]));
    }
}
