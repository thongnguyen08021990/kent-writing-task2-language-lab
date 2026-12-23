import json
repls=[
 ("Income equality alone cannot guarantee happiness","Reducing the income gap alone cannot guarantee happiness"),
 ("Automatic return of every historical object is too simple","Returning every historical object automatically is too simple"),
 ("had to owe wages","still owed wages"),
 ("the search for alien life","the search for life beyond Earth"),
 ("cognitive abilities","mental abilities"),
 ("media reward English more strongly than local language use","English is rewarded more strongly than local language use in the media"),
 ("media influence","the impact of news coverage"),
]
for fn in ['academic-v2.json','2025.json','2026.json','handwriting.json']:
 d=json.load(open(fn))
 def walk(x):
  if isinstance(x,str):
   for a,b in repls: x=x.replace(a,b)
   return x
  if isinstance(x,dict): return {k:walk(v) for k,v in x.items()}
  if isinstance(x,list): return [walk(v) for v in x]
  return x
 d=walk(d); json.dump(d,open(fn,'w'),ensure_ascii=False,indent=1)
print('round6')
