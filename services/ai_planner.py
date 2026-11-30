import json
def generate_itinerary(data, config):
    """Uses OpenAI when configured; otherwise returns a clearly labelled local demo itinerary."""
    if config.get("OPENAI_API_KEY"):
        from openai import OpenAI
        client=OpenAI(api_key=config["OPENAI_API_KEY"])
        prompt=f"""Create a practical {data['days']}-day travel itinerary in {data['language']} as valid JSON.
Fields: summary, days (array of objects with day, title, activities array), estimated_costs (transport, stay, food, activities, total), tips.
Trip: {data['origin']} to {data['destination']}; start {data['start_date']}; {data['travellers']} travellers; budget INR {data['budget']}.
Preferences: {data['preferences']}; transport: {data['transport']}; hotel: {data['hotel']}.
Be realistic, do not claim live availability or make reservations. If uncertain, say estimates require verification."""
        response=client.chat.completions.create(model=config.get("OPENAI_MODEL","gpt-4o-mini"),messages=[{"role":"user","content":prompt}],response_format={"type":"json_object"})
        content=response.choices[0].message.content
        parsed=json.loads(content)
        return json.dumps(parsed,ensure_ascii=False)
    days=int(data["days"])
    itinerary={"demo_mode":True,"summary":f"Starter itinerary for {data['destination']}. Add an OpenAI API key to generate a personalized AI itinerary.","days":[{"day":i+1,"title":f"Day {i+1} — Explore {data['destination']}","activities":["Morning: visit a major local attraction (check current opening hours).","Afternoon: explore a nearby neighbourhood and enjoy local food.","Evening: enjoy a viewpoint or cultural activity; return to your stay."]} for i in range(days)],"estimated_costs":{"transport":"Estimate locally","stay":"Compare hotel options","food":"Plan according to your budget","activities":"Confirm entry fees","total":f"Your budget: INR {data['budget']}"},"tips":["Check weather and opening hours before departure.","Confirm transport and hotel prices directly.","Keep a buffer for unexpected expenses."]}
    return json.dumps(itinerary,ensure_ascii=False)
