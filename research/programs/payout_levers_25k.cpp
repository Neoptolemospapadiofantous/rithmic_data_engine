// 2026-11-02 payout_levers_25k.cpp (founder: "i want to buy an account… test all we can"). Inputs research/programs/inputs_20261101/payout_levers/: the 10:00 pair 1R
// trades 2020-26 in today-equivalent points per contract incl. the 3.5-pt cost (flat2.csv; PRES rows = presence trade 1 MNQ 10 pts). No extra loss cap (the plan's own daily limit only).
// ONE = a single evaluation followed 12 months; REBUY = buy a new evaluation after every failure / blown account inside the 12 months.
// Usage: payout_levers_25k calendar.csv trades.csv plan presence(0|1) eval_MNQ funded_MNQ [horizon_days=252]; env FROM / TO = start-date window.
// every lever for the first payout: plan, trade set, presence, eval size, funded size; single attempt + keep-rebuying chain
#include "paper/payout_sim.hpp"
#include <cstdio>
#include <fstream>
#include <sstream>
#include <map>
#include <algorithm>
using namespace payout;
int main(int argc,char**argv){
  // calendar trades plan pres evalq fundq [H]
  std::vector<std::string> cal; { std::ifstream c(argv[1]); std::string l; while(std::getline(c,l)) if(!l.empty()){ l.erase(std::remove(l.begin(),l.end(),'-'),l.end()); cal.push_back(l);} }
  const std::string plan=argv[3]; const bool pres=atoi(argv[4]); const double eq=atof(argv[5]), fq=atof(argv[6]); const int H=argc>7?atoi(argv[7]):252;
  std::map<std::string,int> idx; for(size_t i=0;i<cal.size();++i) idx[cal[i]]=i;
  std::vector<std::vector<Trade>> TE(cal.size()), TF(cal.size()); std::ifstream f(argv[2]); std::string l;
  while(std::getline(f,l)){ std::stringstream ss(l); std::string k,d,a,b,c,q; std::getline(ss,k,',');std::getline(ss,d,',');std::getline(ss,a,',');std::getline(ss,b,',');std::getline(ss,c,',');std::getline(ss,q,',');
    if(k=="PRES"&&!pres) continue; auto it=idx.find(d); if(it==idx.end()) continue;
    const double pe = k=="PRES"?1:eq, pf = k=="PRES"?1:fq; const double A=atof(a.c_str()),B=std::min(0.0,atof(b.c_str())),C=std::max(0.0,atof(c.c_str()));
    TE[it->second].push_back({A*2*pe,B*2*pe,C*2*pe}); TF[it->second].push_back({A*2*pf,B*2*pf,C*2*pf}); }
  std::vector<const std::vector<Trade>*> PE(cal.size()),PF(cal.size()); for(size_t i=0;i<cal.size();++i){PE[i]=TE[i].empty()?nullptr:&TE[i];PF[i]=TF[i].empty()?nullptr:&TF[i];}
  const Plan* pl=nullptr; for(auto& p:plans()) if(p.name==plan) pl=&p; if(!pl){fprintf(stderr,"no plan\n");return 1;}
  Rules r;
  int n=0,fail=0,inev=0,blown=0,paid=0; std::vector<int> fp; // single attempt, followed H days
  int cn=0; std::vector<int> cfp; double cev=0, cpaid=0; int c6=0,c12=0;  // chain
  for(size_t s0=0; s0+H<=cal.size(); s0+=1){ if(getenv("FROM") && cal[s0]<std::string(getenv("FROM"))) continue; if(getenv("TO") && cal[s0]>std::string(getenv("TO"))) continue; ++n;
    auto e=run_eval(*pl,PE,s0,H,r);
    if(e.failed) ++fail; else if(!e.passed) ++inev; else { auto a=run_account(*pl,PF,s0+e.days,H-e.days,r); if(a.paid){++paid; fp.push_back(e.days+a.first_pay);} else if(a.breach) ++blown; }
    // chain: rebuy on any failure until H
    ++cn; int t=s0, evals=0, first=-1; double tot=0;
    while(t < (int)s0+H){ ++evals; auto e2=run_eval(*pl,PE,t,s0+H-t,r); if(!e2.passed){ t+=std::max(1,e2.days); if(!e2.failed) break; continue; }
      int ft=t+e2.days; auto a=run_account(*pl,PF,ft,s0+H-ft,r); tot+=a.paid_sum; if(a.paid && first<0) first=ft-s0+a.first_pay;
      if(a.breach) t=ft+std::max(1,a.days); else break; }
    cev+=evals; cpaid+=tot; if(first>=0){cfp.push_back(first); c6+=first<=126; c12+=first<=252;} }
  std::sort(fp.begin(),fp.end()); std::sort(cfp.begin(),cfp.end());
  auto w=[&](int D){int c=0;for(int x:fp)c+=x<=D;return 100.0*c/n;};
  printf("%-18s pres%d eval%gMNQ fund%gMNQ | ONE: fail %3.0f%% stuck %3.0f%% blown %3.0f%% | paid 3mo %3.0f%% 6mo %3.0f%% 12mo %3.0f%% | REBUY: paid 6mo %3.0f%% 12mo %3.0f%% median %s mo, evals %.1f, $%4.0f paid/yr\n",
    plan.c_str(),pres,eq,fq,100.0*fail/n,100.0*inev/n,100.0*blown/n,w(63),w(126),w(252),100.0*c6/cn,100.0*c12/cn,
    cfp.size()*2>(size_t)cn? std::to_string(cfp[cn/2]/21).c_str():">12",cev/cn,cpaid/cn*252/H);
}
