#!/usr/bin/env python3
"""Integra in news.json i bigrammi estratti con sito/bigrammi.js.

Uso: python3 sito/bigrammi.py grezzi.txt [AAAA-MM-GG]
Formato di grezzi.txt, una riga per notizia (campi separati da TAB):
  id  lingua(en/it/pt/...)  parole|paragrafi|bigramma:conteggio;...
  id  ESCLUSO  motivo            (articolo non leggibile: pagamento, pdf, blocco)
  TR  bigramma originale  traduzione inglese   (traduzioni aggiuntive, facoltative)
Per le lingue diverse dall'inglese restano solo i bigrammi presenti nel dizionario TR.
Non modifica altri campi delle notizie.
"""
import json, sys, collections, datetime
STOP=['across', 'all', 'along', 'already', 'ancora', 'any', 'attraverso', 'because', 'between', 'both', 'come', 'cui', 'dall', 'dell', 'during', 'each', 'essa', 'esse', 'esses', 'every', 'ieri', 'infatti', 'just', 'last', 'made', 'mais', 'make', 'most', 'nell', 'next', 'não', 'oggi', 'ora', 'own', 'può', 'quanto', 'que', 'quei', 'quel', 'quell', 'quindi', 'recently', 'secondo', 'solo', 'some', 'soprattutto', 'stesse', 'stesso', 'sull', 'tempo', 'that', 'then', 'through', 'today', 'toward', 'towards', 'under', 'used', 'using', 'verso', 'which', 'while', 'without']
BOIL=['abbiamo ancora', 'access expert', 'ad-free experience', 'announced plans', 'any robot', 'any time', 'apply only', 'automated means', 'aws networking', 'capital partners', 'choices apply', 'company already', 'company announced', 'company news', 'company stated', 'completely ad-free', 'continue without', 'cyber monday', 'deeper dive', 'denying consent', 'engineering stories', 'every week', 'exclusive content', 'expert insights', 'features unavailable', 'finance readers', 'freely give', 'information across', 'inscreva-se gratuitamente', 'intelligence every', 'latest networking', 'latest research', 'make related', 'managing director', 'market intelligence', 'networking supplement', 'nostro paese', 'people familiar', 'preferences panel', 'press release', 'primeira mão', 'quantum zeitgeist', 'qubits across', 'related features', 'reuters reported', 'scorsa settimana', 'six months', 'stock portfolio', 'supplement touring', 'today announced', 'touring aws', 'twelve months', 'ultimi sei', 'watching next', 'without accepting']
TR={"tecnologie quantistiche": "quantum technologies", "computer quantistici": "quantum computers", "calcolo quantistico": "quantum computing", "crittografia post-quantistica": "post-quantum cryptography", "commissione europea": "european commission", "stati membri": "member states", "unione europea": "european union", "sovranità tecnologica": "technological sovereignty", "strategia nazionale": "national strategy", "strategia italiana": "national strategy", "competenze scientifiche": "scientific skills", "ricerca scientifica": "scientific research", "infrastrutture critiche": "critical infrastructure", "sicurezza economica": "economic security", "scala industriale": "industrial scale", "capacità industriale": "industrial capacity", "investimenti privati": "private investment", "atomi neutri": "neutral atoms", "stati uniti": "united states", "distribuzione quantistica": "quantum key distribution", "finanziamenti pubblici": "public funding", "fondi pnrr": "recovery plan funds", "pnrr rischiamo": "recovery plan funds", "acquisti pubblici": "public procurement", "appalti pubblici": "public procurement", "infrastrutture digitali": "digital infrastructure", "imprese italiane": "italian companies", "aziende nazionali": "national companies", "industria italiana": "italian industry", "regno unito": "united kingdom", "agenzia spaziale": "space agency", "esplorazione spaziale": "space exploration", "proposta europea": "european proposal", "ecosistema nazionale": "national ecosystem", "risorse finanziarie": "financial resources", "nuove infrastrutture": "new infrastructure", "infrastrutture produttive": "production infrastructure", "rischi informatici": "cyber risks", "attenzione istituzionale": "institutional attention", "maturità tecnologica": "technological maturity", "normativa europea": "european regulation", "tecnologie considerate": "technologies considered", "considerate strategiche": "strategic technologies", "computer tradizionali": "classical computers", "calcolo tradizionale": "classical computing", "ricerca industriale": "industrial research", "sviluppo sperimentale": "experimental development", "startup innovative": "innovative startups", "nuovi materiali": "new materials", "fondo sviluppo": "development fund", "eccellenze accademiche": "academic excellence", "rapporto annuale": "annual report", "fase sperimentale": "experimental phase", "dati reali": "real data", "rivista scientifica": "scientific journal", "alte prestazioni": "high-performance computing", "high performance": "high-performance computing", "performance computing": "high-performance computing", "paese europeo": "european country", "computadores quânticos": "quantum computers", "computação quântica": "quantum computing", "qubits lógicos": "logical qubits", "qubits físicos": "physical qubits", "átomos neutros": "neutral atoms", "inteligência artificial": "artificial intelligence", "escala industrial": "industrial scale", "rodada série": "funding round", "valor total": "total capital", "conselho europeu": "european innovation council", "processar informações": "process information", "próxima onda": "next wave", "onda tecnológica": "technology wave", "novos unicórnios": "new unicorns", "maior captação": "record fundraising", "quantum computer": "quantum computers", "two-qubit gate": "two-qubit gates", "logical qubit": "logical qubits", "quantum technology": "quantum technologies", "post-quantum encryption": "post-quantum cryptography", "fault-tolerant computation": "fault-tolerant quantum", "error-correcting code": "error correction", "quantum error": "error correction", "national laboratories": "national laboratory", "tech sovereignty": "technological sovereignty", "european defence": "european defence", "defense applications": "defence applications", "defense systems": "defence systems"}
def main():
    raw=sys.argv[1]; day=sys.argv[2] if len(sys.argv)>2 else datetime.date.today().isoformat()
    P='news.json'; d=json.load(open(P)); idx={x['id']:x for x in d['notizie']}
    rows=[l.rstrip('\n').split('\t') for l in open(raw,encoding='utf-8') if l.strip()]
    for r in rows:
        if r[0]=='TR' and len(r)>=3: TR[r[1].strip().lower()]=r[2].strip().lower()
    n=0
    for r in rows:
        if r[0]=='TR' or r[0] not in idx: continue
        x=idx[r[0]]
        if r[1]=='ESCLUSO':
            x['bigrammi']=[]; x['testo']={'escluso':(r[2] if len(r)>2 else ''),'estratto':day}; n+=1; continue
        lang=r[1]; nw,np_,bg=r[2].split('|',2); acc=collections.Counter()
        for it in bg.split(';'):
            if ':' not in it: continue
            b,c=it.rsplit(':',1)
            if ' ' not in b: continue
            a1,a2=b.split(' ',1)
            if a1 in STOP or a2 in STOP or b in BOIL: continue
            if lang!='en' and b not in TR: continue
            acc[TR.get(b,b)]+=int(c)
        x['bigrammi']=[[b,c] for b,c in acc.most_common()]
        x['testo']={'parole':int(nw),'lingua':lang,'estratto':day}; n+=1
    json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
    print('notizie aggiornate:',n)
if __name__=='__main__': main()
