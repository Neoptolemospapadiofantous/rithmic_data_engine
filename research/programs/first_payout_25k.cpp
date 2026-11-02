// time from evaluation start to the first payout, Tradeify Select Daily 25K, trades given in points per contract + contracts
#include "paper/payout_sim.hpp"
#include <cstdio>
#include <fstream>
#include <sstream>
#include <map>
#include <algorithm>
int main(int argc,char**argv){
  std::vector<std::string> cal; { std::ifstream c(argv[1]); std::string l; while(std::getline(c,l)) if(!l.empty()){ l.erase(std::remove(l.begin(),l.end(),'-'),l.end()); cal.push_back(l);} }
  bool with_pres = argc>3 && std::string(argv[3])=="pres";
  std::map<std::string,int> idx; for(size_t i=0;i<cal.size();++i) idx[cal[i]]=i;
  std::vector<std::vector<payout::Trade>> T(cal.size()); std::ifstream f(argv[2]); std::string l;
  while(std::getline(f,l)){ std::stringstream ss(l); std::string k,d,a,b,c,q; std::getline(ss,k,',');std::getline(ss,d,',');std::getline(ss,a,',');std::getline(ss,b,',');std::getline(ss,c,',');std::getline(ss,q,',');
    if(k=="PRES"&&!with_pres) continue; auto it=idx.find(d); if(it==idx.end()) continue; double n=atof(q.c_str());
    T[it->second].push_back({atof(a.c_str())*2*n, std::min(0.0,atof(b.c_str()))*2*n, std::max(0.0,atof(c.c_str()))*2*n}); }
  std::vector<const std::vector<payout::Trade>*> P(cal.size()); for(size_t i=0;i<cal.size();++i) P[i]=T[i].empty()?nullptr:&T[i];
  const payout::Plan* pl=nullptr; for(auto& p:payout::plans()) if(p.name==std::string("select_daily_25k")) pl=&p;
  payout::Rules r; r.loss_stop=300;
  const int H=126;   // follow each account 6 months (126 trading days) from the evaluation start; starts with < 126 days of data left are dropped
  for(int from: {0,1}){ std::vector<int> tot; int n=0,fail=0,open_eval=0,blown=0,alive_unpaid=0;
    for(size_t s0=0; s0+H<=cal.size(); ++s0){ if(from==1 && cal[s0]<(getenv("FROM")?getenv("FROM"):"20250101")) continue; if(getenv("TO") && cal[s0]>std::string(getenv("TO"))) continue;
      ++n; auto e=payout::run_eval(*pl,P,s0,H,r);
      if(e.failed){ ++fail; continue; } if(!e.passed){ ++open_eval; continue; }
      auto a=payout::run_account(*pl,P,s0+e.days,H-e.days,r);
      if(a.paid) tot.push_back(e.days+a.first_pay); else if(a.breach) ++blown; else ++alive_unpaid; }
    std::sort(tot.begin(),tot.end()); auto within=[&](int D){int c=0; for(int t:tot) c+=t<=D; return n?100.0*c/n:0;};
    printf("%s starts %4d | paid within 1 mo %4.1f%%  2 mo %4.1f%%  3 mo %4.1f%%  4 mo %4.1f%%  6 mo %4.1f%% | eval failed %4.1f%%, still in eval %4.1f%%, funded blown unpaid %4.1f%%, funded alive unpaid %4.1f%%\n",
      from?"2025-26":"2020-26",n,within(21),within(42),within(63),within(84),within(126),n?100.0*fail/n:0,n?100.0*open_eval/n:0,n?100.0*blown/n:0,n?100.0*alive_unpaid/n:0); }
}
