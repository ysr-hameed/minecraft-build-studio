// CPU-only. The model can select values from this grammar and cannot invoke tools.
import { getLlama, LlamaChatSession } from 'node-llama-cpp'
import fs from 'node:fs'
const llama=await getLlama({gpu:false,build:'never'})
const model=await llama.loadModel({modelPath:'planner.gguf'})
const ctx=await model.createContext({contextSize:2048,threads:3})
const session=new LlamaChatSession({contextSequence:ctx.getSequence()})
const choices={
  building:['observatory','library','cafe','greenhouse','workshop','shrine','cottage','station','lighthouse','castle','tower','bridge','pagoda','pyramid','modern house','cabin','pool','villa'],
  material:['stone','oak','brick','birch','sandstone','quartz','spruce'],
  roof:['copper','red','black','blue','gold','green','white'],
  size:['tiny','medium','large'],
  detail:['telescope','bookshelves','planters','counter','altar','workbench','bench'],
  yard:['garden','pool','path']
}
const grammar=await llama.createGrammarForJsonSchema({type:'object',properties:Object.fromEntries(Object.entries(choices).map(([k,v])=>[k,{enum:v}]))})
const question='Plan an ambitious, furnished architectural landmark from the available systems. Match the main function first. Use large for a detailed build, medium for a restrained design and tiny only when expressly requested. Choose a contrasting structure, roof and landscaped approach. Stargazing calls for an observatory with telescope, reading for a library with bookshelves, transit for a station with bench. Preserve explicit preferences. Return one object with these fields and allowed options: '+JSON.stringify(choices)+'\nBuilding request: '+JSON.stringify(process.env.IDEA)
const raw=await session.prompt(question,{grammar,temperature:0,maxTokens:175})
const obj=grammar.parse(raw)
for(const [key,values] of Object.entries(choices)) if(!values.includes(obj[key]))throw Error('Invalid '+key)
console.log('CPU planner selection',JSON.stringify(obj))
fs.writeFileSync('proposal.json',JSON.stringify(obj))
await ctx.dispose();await model.dispose();await llama.dispose()
