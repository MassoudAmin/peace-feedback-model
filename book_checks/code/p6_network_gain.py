"""Theorem 7 (network form): m loops, each with a learned model; Gamma[i,j] = gain from model error in loop j to the state of loop i.
Sharpness system: x_{k+1} = Gamma e_k, e^j_k = eps_j + kappa_j x^j_k, data sets D_j = {0}.
Case 1: rho(K Gamma) < 1 -> states converge to Gamma (I - K Gamma)^{-1} eps.
Case 2: every loop passes its own test gamma_ii kappa_i < 1, but rho(K Gamma) > 1 -> divergence."""
import numpy as np
eps=np.array([0.05,0.03,0.04])
def run(G,kap,T):
    K=np.diag(kap); x=np.zeros(3); mx=0
    for k in range(T):
        x=G@(eps+kap*x); mx=max(mx,np.abs(x).max())
    return x,mx,max(abs(np.linalg.eigvals(K@G)))
G1=np.array([[0.30,0.20,0.00],[0.10,0.25,0.15],[0.20,0.00,0.30]]); k1=np.array([1.2,1.5,1.0])
x,mx,rho=run(G1,k1,400); bound=G1@np.linalg.solve(np.eye(3)-np.diag(k1)@G1,eps)
print(f"case 1: rho(K Gamma) = {rho:.3f}; own-loop products {np.round(np.diag(G1)*k1,3)}; limit {np.round(x,4)}; bound {np.round(bound,4)}; gap {np.abs(x-bound).max():.1e}")
G2=np.array([[0.30,0.90,0.00],[0.80,0.25,0.15],[0.20,0.00,0.30]])
x,mx,rho=run(G2,k1,200)
print(f"case 2: rho(K Gamma) = {rho:.3f}; own-loop products {np.round(np.diag(G2)*k1,3)}; largest state after 200 steps {mx:.2e}")
