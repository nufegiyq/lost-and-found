package lostfound;
import java.util.*;
import org.geysermc.event.subscribe.Subscribe;
import org.geysermc.geyser.api.entity.custom.CustomEntityDefinition;
import org.geysermc.geyser.api.event.java.ServerSpawnEntityEvent;
import org.geysermc.geyser.api.event.lifecycle.GeyserDefineEntitiesEvent;
import org.geysermc.geyser.api.extension.Extension;
import org.geysermc.geyser.api.util.Identifier;

/** Shows Bedrock players the gremlins' own bodies. Every other animal is left alone. */
public class LostFoundExtension implements Extension {
    private final Map<String, CustomEntityDefinition> bodies = new HashMap<>();
    public LostFoundExtension() { for (String w : List.of("clerk", "moss", "barrel", "gopher", "packrat")) bodies.put(w, CustomEntityDefinition.of(Identifier.of("lostfound:" + w))); }
    @Subscribe public void onDefine(GeyserDefineEntitiesEvent event) { bodies.values().forEach(event::register); logger().info(bodies.size() + " gremlin bodies registered"); }
    @Subscribe public void onSpawn(ServerSpawnEntityEvent event) {
        if (!(System.getProperties().get("lostfound.ids") instanceof Map<?, ?> ids) || !(ids.get(event.uuid()) instanceof String who)) return;
        event.definition(bodies.get(who)); logger().info("Showing the " + who + " to a Bedrock player");
    }
}
