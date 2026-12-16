"""Original Italian candidates for a structural and typography test, not approved prose."""
import itertools, json, random
from pathlib import Path
ROOT=Path(__file__).parent

def lines(s): return [x.strip() for x in s.strip().split('|') if x.strip()]

def groups(s):
    return [(v.strip(),lines(items)) for line in s.strip().splitlines() for v,items in [line.split(':',1)]]

topics=lines('''La libertà|La maturità|La cura|La gentilezza|La saggezza|La consapevolezza|La pazienza|La serenità|La fiducia|La lucidità|La comprensione|La crescita|La presenza|La dignità|La responsabilità|La curiosità|La creatività|La misura|L’autonomia|L’equilibrio|Il coraggio|Il rispetto|Il cambiamento|Il discernimento|Il dialogo|L’ascolto|L’apertura|La sensibilità|La ricerca interiore|La vita interiore''')
pred=lines('''ha molte forme:|si coltiva anche così:|ha gesti discreti:|passa anche da qui:|prende forma anche così:|ha anche questa via:|si costruisce nel quotidiano:|ha piccoli gesti:|ha radici quotidiane:|si alimenta anche così:|non ha un’unica strada:|si nutre di gesti semplici:|ha una via possibile:|si manifesta anche così:|ha un possibile punto di partenza:|può cominciare da qui:|ha più di una voce:|ha un volto quotidiano:|si esercita anche così:|ha anche questa possibilità:|può trovare spazio così:|non richiede gesti grandiosi:|ha una forma discreta:|si rinnova anche così:|ha un possibile alleato:|può prendere forma nel quotidiano:|ha piccoli inizi:|ha anche una dimensione concreta:|si incontra nei gesti ordinari:|ha una strada silenziosa:|può nascere da un gesto semplice:|si esprime anche così:|ha una porta possibile:|ha un ritmo personale:|può avere questo inizio:|si coltiva a piccoli passi:|ha anche una pratica quotidiana:|si alimenta di attenzione:|può avere un volto semplice:|ha una possibilità concreta:''')
contexts=lines('''Se il giorno è faticoso|Se il tempo lo consente|Quando trovi un momento quieto|Se senti il bisogno di una pausa|Quando hai spazio per riflettere|Se una domanda ti accompagna|Quando cerchi maggiore chiarezza|Se vuoi esplorare una possibilità|Quando ripensi alle tue scelte|Se una certezza vacilla|Quando hai voglia di capire|Se desideri un momento di ascolto|Quando il ritmo rallenta|Se il dubbio ti visita|Quando ti concedi un intervallo|Se vuoi cambiare prospettiva|Quando ne senti il desiderio|Se il futuro appare incerto|Quando una scelta ti interroga|Se vuoi fare un piccolo passo|Quando cerchi un equilibrio|Se hai bisogno di orientarti|Quando puoi fermarti un istante|Se vuoi fare spazio a qualcosa di nuovo|Quando il silenzio ti accompagna|Se hai un momento per te|Quando cerchi parole più sincere|Se vuoi osservare meglio|Quando un ricordo ritorna|Se ti accorgi di una possibilità|Quando la fretta si attenua|Se vuoi ascoltarti con attenzione|Quando senti curiosità|Se una domanda resta aperta|Quando puoi prenderti del tempo|Se vuoi esplorare un dubbio|Quando emerge una differenza|Se desideri maggiore consapevolezza|Quando cerchi una via diversa|Se una giornata cambia ritmo|Quando le attese mutano|Se vuoi comprendere un’esperienza|Quando ti senti pronto|Se qualcosa ti invita a riflettere|Quando incontri un’incertezza|Se vuoi dare spazio all’ascolto|Quando sei lontano dalla fretta|Se cerchi un nuovo punto di vista|Quando il presente chiede attenzione|Se desideri un gesto di cura|Quando il pensiero torna a una scelta|Se una possibilità ti incuriosisce|Quando osservi ciò che cambia|Se vuoi ritrovare una direzione|Quando hai modo di ascoltare|Se desideri guardare oltre l’abitudine|Quando una pausa diventa possibile|Se vuoi avvicinarti a una domanda|Quando il tempo lascia spazio|Se trovi un istante di calma''')
advice=lines('prova a|puoi scegliere di|concediti di|prenditi il tempo per|considera la possibilità di')
verbs=groups('''riconoscere:un bisogno|un limite|una paura|un desiderio|una risorsa|un cambiamento
ascoltare:un’opinione diversa|una domanda difficile|una voce discreta|un racconto inatteso|un punto di vista|una preoccupazione
rivedere:una certezza|un’abitudine|un giudizio|una scelta|una convinzione|un’aspettativa
osservare:una reazione|un’abitudine|una differenza|un dettaglio|una trasformazione|un’emozione
esplorare:un’alternativa|una possibilità|una domanda|un interesse|una prospettiva|un’idea
considerare:un’alternativa|un limite|una conseguenza|un’opportunità|un’esigenza|una sfumatura
comprendere:un disaccordo|un bisogno|un’emozione|un’esperienza|una reazione|una scelta
accogliere:una domanda|un’incertezza|una differenza|una novità|un’emozione|una pausa
valutare:una scelta|una proposta|una possibilità|una conseguenza|un impegno|un’alternativa
apprezzare:una pausa|un piccolo progresso|un gesto gentile|una scoperta|un momento quieto|una differenza
rispettare:una differenza|un confine|una scelta altrui|un bisogno|un ritmo personale|un’opinione diversa
ricordare:un’esperienza|un gesto gentile|un insegnamento|un momento significativo|una scoperta|una scelta
custodire:un ricordo|un affetto|una curiosità|una speranza|un impegno|una memoria
ripensare:un’esperienza|una decisione|una priorità|un progetto|un’intenzione|un’abitudine
esaminare:una scelta|un giudizio|un’aspettativa|un’idea|una reazione|una priorità
ammettere:un errore|un limite|un’incertezza|un dubbio|un bisogno|una difficoltà
esprimere:un bisogno|una gratitudine|un dubbio|un desiderio|un’incertezza|una preferenza
condividere:un’esperienza|una domanda|un pensiero|una preoccupazione|una scoperta|un’incertezza
cercare:un confronto|una prospettiva diversa|un equilibrio|una possibilità|una spiegazione|un’alternativa
immaginare:un’alternativa|una prospettiva diversa|un percorso nuovo|una possibilità|un cambiamento|una soluzione
riscoprire:un interesse|un piacere semplice|un ricordo|una curiosità|un talento|una passione
coltivare:una curiosità|un interesse|una capacità|un’amicizia|un’abitudine gentile|una passione
proteggere:un confine|un momento di riposo|uno spazio personale|un legame|una scelta libera|un tempo di ascolto
rileggere:un’esperienza|una scelta|un ricordo|un pensiero|una pagina della propria storia|un avvenimento
valorizzare:un piccolo progresso|un gesto gentile|una risorsa|una capacità|una differenza|un contributo
accettare:un limite|un’incertezza|un cambiamento|una differenza|una pausa|una risposta incompleta
chiarire:un’intenzione|un bisogno|un equivoco|un dubbio|una preferenza|una domanda
formulare:una domanda|un’ipotesi|una richiesta|un pensiero|una proposta|un’alternativa
notare:un cambiamento|una sfumatura|un piccolo progresso|un dettaglio|una reazione|un gesto gentile
individuare:un bisogno|un’alternativa|una priorità|un limite|una risorsa|un’opportunità
praticare:la pazienza|l’ascolto|la gentilezza|la misura|il rispetto|l’attenzione
imparare:un gesto nuovo|una pratica utile|una parola diversa|una lezione|un modo di ascoltare|una capacità
sperimentare:un approccio diverso|una pratica nuova|un ritmo più lento|un modo di ascoltare|una prospettiva|un piccolo cambiamento
incontrare:un punto di vista diverso|una domanda nuova|una persona diversa|un’esperienza inattesa|un’idea diversa|una possibilità
avvicinare:una prospettiva lontana|un tema difficile|un ricordo delicato|un’esperienza nuova|un pensiero insolito|una domanda aperta
approfondire:un tema|un dubbio|un interesse|una domanda|un pensiero|un’idea
ridimensionare:un’aspettativa|una pretesa|un giudizio affrettato|un timore|un obbligo non necessario|una richiesta
sospendere:un giudizio|una conclusione affrettata|una decisione non urgente|un’ipotesi|una certezza|una reazione impulsiva
raccogliere:un’impressione|un pensiero|una testimonianza|un’osservazione|un ricordo|una domanda
riformulare:un pensiero|una domanda|un giudizio|un’intenzione|una richiesta|un’idea
scegliere:una priorità|una pausa|un gesto gentile|un’alternativa|un impegno|un tempo di ascolto
preparare:un momento di riflessione|un confronto|una domanda|una scelta|una pausa|un incontro
conservare:un ricordo|un desiderio|un insegnamento|un interesse|una speranza|una curiosità
lasciare spazio a:una domanda|un’incertezza|una pausa|un’alternativa|un’opinione diversa|un desiderio
dare valore a:un gesto gentile|un momento quieto|un piccolo progresso|un contributo|una scoperta|una differenza
prestare attenzione a:un bisogno|una reazione|una sfumatura|un confine|un dettaglio|un cambiamento
fare pace con:un limite|un errore|un’incertezza|una scelta passata|una fragilità|una delusione
fare spazio a:un’idea nuova|un momento quieto|un’altra prospettiva|un pensiero diverso|un interesse|un dubbio
interrogarsi su:una scelta|una priorità|un desiderio|un giudizio|un’aspettativa|un’abitudine
riflettere su:un’esperienza|un cambiamento|un limite|una possibilità|un bisogno|un incontro''')
mods=lines('con calma|con curiosità|con attenzione|con rispetto|con apertura')
subj=lines('''il futuro|il presente|il ricordo|il dialogo|il dubbio|il cammino|il ritmo quotidiano|il nostro equilibrio|il pensiero|il confronto|il mondo circostante|il tempo|il paesaggio interiore|il contesto|il percorso|il quotidiano|il nostro sguardo|il momento|il risultato|il significato delle cose''')
preds=lines('''appare incerto|sembra mutare|resta poco chiaro|richiede tempo|non offre risposte immediate|si mostra diverso dal previsto|appare difficile da comprendere|lascia spazio a nuove domande|sembra cambiare direzione|non coincide con le aspettative|appare meno familiare|richiede pazienza|sembra meno prevedibile|cambia lentamente|offre prospettive inattese''')
fsub=lines('''la giornata|la strada|la memoria|la situazione|la scelta|la realtà|la prospettiva|la conversazione|la ricerca|la relazione|la decisione|la nostra esperienza|la risposta|la direzione|la comprensione|la nostra visione|la questione|la vicenda|la possibilità|la riflessione''')
fpred=lines('''appare incerta|sembra mutare|resta poco chiara|richiede tempo|non offre risposte immediate|si mostra diversa dal previsto|appare difficile da comprendere|lascia spazio a nuove domande|sembra cambiare direzione|non coincide con le aspettative|appare meno familiare|richiede pazienza|sembra meno prevedibile|cambia lentamente|offre prospettive inattese''')
endverbs=groups('''pretendere:risposte immediate|certezze assolute|risultati perfetti|un consenso unanime|una soluzione immediata|una comprensione totale
esigere:la perfezione|una risposta immediata|un accordo assoluto|una certezza definitiva|un esito impeccabile|una soluzione unica
inseguire:l’approvazione altrui|la perfezione|un consenso assoluto|una certezza impossibile|una conferma continua|un risultato ideale
forzare:il ritmo delle cose|una decisione|una risposta|un accordo|un cambiamento|una conclusione
negare:la complessità delle cose|le proprie emozioni|le differenze|i propri limiti|il valore delle domande|la possibilità di cambiare
sminuire:un piccolo progresso|il valore del percorso|la propria esperienza|le esigenze altrui|il peso delle emozioni|la complessità di una scelta
ignorare:le conseguenze|le differenze|i propri limiti|le proprie necessità|i confini altrui|la complessità della situazione
trascurare:il proprio riposo|le esigenze altrui|i propri confini|le conseguenze delle proprie azioni|il valore dell’ascolto|il tempo necessario
confondere:la fretta con l’urgenza|la paura con la colpa|il dubbio con il fallimento|il silenzio con l’accordo|la differenza con la distanza|la stanchezza con la debolezza
scambiare:il consenso per verità|la fretta per chiarezza|la paura per un difetto|il dubbio per incapacità|la pausa per una sconfitta|la differenza per ostilità
imporre:una conclusione|un punto di vista|una risposta|un ritmo agli altri|una certezza agli altri|un giudizio definitivo
ridurre:la vita a risultati|un’esperienza a un errore|una persona a un giudizio|un dubbio a una colpa|la complessità a una formula|un percorso a un esito
perdere di vista:le proprie possibilità|i propri valori|il rispetto degli altri|la libertà altrui|la complessità delle cose|il valore dei piccoli passi
misurare:ogni gesto in risultati|il proprio valore in successi|ogni scelta in guadagni|la vita in traguardi|la serenità in certezze|ogni relazione in conferme
trasformare:un dubbio in colpa|una paura in condanna|un errore in un’identità|una differenza in un ostacolo|un limite in un giudizio|un desiderio in un obbligo
attribuire:colpe senza ragione|intenzioni senza evidenza|valori soltanto ai risultati|significati senza contesto|certezze ai propri timori|giudizi a semplici differenze
anticipare:ogni risposta|ogni conclusione|tutte le conseguenze|tutti i giudizi|ogni possibile obiezione|tutte le scelte altrui
sacrificare:il riposo necessario|il rispetto di sé|l’ascolto degli altri|la propria autonomia|la libertà altrui|la propria capacità di scegliere
rinnegare:le proprie domande|la propria esperienza|i propri bisogni|la possibilità di cambiare|il valore delle differenze|il proprio cammino
cancellare:il valore delle esperienze|le sfumature delle cose|il peso delle conseguenze|le proprie necessità|il senso delle domande|la possibilità di un’alternativa''')
endmods=['senza','senza dover','senza voler','senza cercare di','senza finire per']

def norm(s): return ' '.join(s.casefold().replace('’',"'").split())
def prefix_free(items):
    # retain shortest first; no retained token tuple is prefix of another
    out=[]; seen=set()
    for t in sorted(set(items),key=lambda x:(len(x.split()),x)):
        k=tuple(norm(t).split())
        if any(k[:i] in seen for i in range(1,len(k)+1)): continue
        seen.add(k);out.append(t)
    return out

def candidates():
    refl=prefix_free([f'{t} {p}' for t,p in itertools.product(topics,pred)])
    adv=prefix_free([f'{c}, {a}' for c,a in itertools.product(contexts,advice)])
    core=prefix_free([f'{v} {o} {m}' for v,oo in verbs for o in oo for m in [q if q.split()[-1] not in norm(v+' '+o).split() else 'con delicatezza' for q in mods]])
    end=list(set([f'anche quando {s} {p}.' for s,p in list(itertools.product(subj,preds))+list(itertools.product(fsub,fpred))]+[f'{m} {v} {o}.' for v,oo in endverbs for o,m in itertools.product(oo,endmods)]))
    banks=[refl,adv,core,sorted(end)]
    for i,b in enumerate(banks): random.Random(20261214+i).shuffle(b)
    return banks

if __name__=='__main__':
    b=candidates();print([(len(x),round(sum(len(t.split()) for t in x)/len(x),2)) for x in b])
