package hiou.hicham.customerservice.controllers;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

/**
 * Branche de laboratoire, à ne jamais fusionner.
 * Correction : la saisie est passée en paramètre, elle n'est plus interprétée comme du SQL.
 */
@RestController
@RequestMapping("/labo")
public class LaboRechercheController {

    private final JdbcTemplate jdbc;

    public LaboRechercheController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/clients")
    public List<Map<String, Object>> rechercher(@RequestParam String nom) {
        return jdbc.queryForList("SELECT * FROM customer WHERE last_name = ?", nom);
    }
}
