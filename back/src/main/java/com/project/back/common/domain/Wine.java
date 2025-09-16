package com.project.back.common.domain;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.math.BigDecimal;

// Wine.java
@Entity
@Table(name = "wines")
@Getter @Setter @NoArgsConstructor @AllArgsConstructor
public class Wine {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "name", nullable = false, length = 100)
    private String name;

    @Column(name = "vintage")
    private Integer vintage;

    @Column(name = "winery", length = 100)
    private String winery;

    @Column(name = "country", length = 50)
    private String country;

    @Column(name = "region", length = 50)
    private String region;

    @Column(name = "price")
    private Integer price;

    @Column(name = "img_url", length = 200)
    private String imgUrl;

    @Column(name = "abv", precision = 4, scale = 2)
    private BigDecimal abv;

    @Column(name = "type", length = 20)
    private String type;

    @Column(name = "description", columnDefinition = "TEXT")
    private String description;

    @Column(name = "rating", precision = 3, scale = 2)
    private BigDecimal rating = BigDecimal.valueOf(0.0);

    @Column(name = "expert_rating", precision = 3, scale = 2)
    private BigDecimal expertRating = BigDecimal.valueOf(0.0);
}