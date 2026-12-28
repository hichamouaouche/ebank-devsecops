package hiou.hicham.customerservice.controllers;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

/**
 * DÉFAUT VOLONTAIRE - branche de laboratoire, à ne jamais fusionner.
 * La saisie de l'utilisateur est concaténée dans la requête SQL (injection SQL).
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
        String sql = "SELECT * FROM customer WHERE last_name = '" + nom + "'";
        return jdbc.queryForList(sql);
    }
}
